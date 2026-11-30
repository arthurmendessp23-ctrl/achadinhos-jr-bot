"""Durable local jobs with dispatch authorized explicitly per group."""
import os
import signal
import threading
import time
import sqlite3
from google.api_core.exceptions import GoogleAPICallError

from .config import data_directory, load_profile
from .platform import Platform
from .operations import Operations
from .repository import now,AccessDenied
from .scout import Scout
from .distribution import Distribution
from .private_bot import PrivateBot
from .automations import Automations
from .calendar import Calendar
from .imports import Imports
from .results import Results
from .notifications import Notifications
from .billing import Billing
from .migration import Migration
from .link_ingestion import Links
from .demo_operating import Demo
from .web_whatsapp import WebRunner
from .operational_logs import cleanup as cleanup_logs,record,worker_status


def publish_pending(distribution, stopped):
    """Poll publication independently of the worker's maintenance and imports."""
    dispatches = []
    last_dispatch = 0
    prefer_manual = True
    next_telemetry = 0
    next_attempt = 0
    storage_failures = 0

    def dispatch(recent_manual):
        nonlocal last_dispatch, next_attempt, storage_failures
        try:
            if distribution.tick(recent_manual=recent_manual,recover=False):
                last_dispatch = time.monotonic()
            if time.monotonic()>=next_attempt:storage_failures=0
        except (GoogleAPICallError, sqlite3.Error):
            storage_failures+=1
            next_attempt=time.monotonic()+min(60,2**min(storage_failures+1,6))
            print('Fila aguardando recuperação do armazenamento.', flush=True)

    while not stopped.is_set():
        instant = time.monotonic()
        dispatches = [(thread, started) for thread, started in dispatches if thread.is_alive()]
        if len(dispatches) < 2 and instant>=next_attempt:
            thread = threading.Thread(target=dispatch, args=(prefer_manual,), daemon=True)
            thread.start()
            dispatches.append((thread, instant))
            prefer_manual = not prefer_manual
        if instant >= next_telemetry:
            age = max((instant - started for thread, started in dispatches if thread.is_alive()), default=0)
            worker_status('dispatch', instant - last_dispatch < 10 or age > 5,
                          'storage_error' if instant<next_attempt else 'stalled' if age > 120 else 'running')
            next_telemetry = instant + 5
        stopped.wait(2)
    for thread, _ in dispatches:
        thread.join(timeout=2)


def main():
    profile = load_profile()
    default_parallelism=1 if profile.name=='development' else 2
    configured_parallelism=os.environ.get('FILIAUTO_SCOUT_PARALLELISM','')
    scout_parallelism=int(configured_parallelism) if configured_parallelism in {'1','2'} else default_parallelism
    if profile.name!='production':os.environ.setdefault("FIRESTORE_EMULATOR_HOST", profile.firestore_host)
    platform = Platform(profile)
    operations = Operations(platform)
    web_runner = WebRunner(operations) if profile.name=='development' else None
    stopped = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stopped.set())
    signal.signal(signal.SIGINT, lambda *_: stopped.set())
    web_thread = threading.Thread(target=web_runner.run,args=(stopped,),daemon=True) if web_runner else None
    if web_thread:web_thread.start()
    next_cleanup = 0
    next_background = 0
    next_telemetry = 0
    next_log_cleanup = 0
    next_automation = 0
    next_links = 0
    next_tasks = {}
    calendar_ready = False
    results = Results(operations)
    notifications = Notifications(operations)
    automation_threads = {}
    publication_thread = None
    scout_thread = None
    links_thread = None
    automations = Automations(operations)
    distribution = Distribution(operations, transport=web_runner.dispatch if web_runner else None)
    schedules_ready = False
    storage_failures = 0
    print('Worker Filiauto iniciado.',flush=True)
    def idle_poll(name,work,delay):
        if time.monotonic()<next_tasks.get(name,0):return
        worked=work()
        next_tasks[name]=time.monotonic()+(0 if worked else delay)

    def run_links():
        try:
            Links(operations).tick()
        except (GoogleAPICallError,sqlite3.Error):
            print('Leitura de links aguardando recuperação do armazenamento.',flush=True)

    def run_automation(row):
        try:
            automations.tick(row=row)
        except (GoogleAPICallError,sqlite3.Error):
            record(platform.db,'database_error',operation=row.get('tenantId'),automation=row.get('automationId'))
        except (ValueError,AccessDenied):
            print('Automação aguardando recuperação ou revisão.',flush=True)

    def run_scout():
        try:
            Scout(operations).tick()
        except (GoogleAPICallError,ValueError,AccessDenied,sqlite3.Error):
            print('Garimpo aguardando recuperação ou revisão.',flush=True)
    while not stopped.is_set():
        try:
            if not schedules_ready:
                automations.restore_legacy_group_quota()
                automations.restore_missing_group_schedules()
                distribution.repair_publication_waits()
                schedules_ready = True
            if publication_thread is None or not publication_thread.is_alive():
                publication_thread = threading.Thread(target=publish_pending, args=(distribution, stopped), daemon=True)
                publication_thread.start()
            try:
                idle_poll('index',operations.search.work,8)
            except sqlite3.Error:
                print('Índice de busca aguardando recuperação; dados canônicos preservados.',flush=True)
            idle_poll('render',operations.process_one,4)
            if time.monotonic()>=next_links and (links_thread is None or not links_thread.is_alive()):
                links_thread=threading.Thread(target=run_links,daemon=True)
                links_thread.start()
                next_links=time.monotonic()+4
            idle_poll('demo',Demo(platform).tick,10)
            if not calendar_ready:calendar_ready = Calendar(operations).migrate()
            idle_poll('import',Imports(operations).tick,8)
            idle_poll('migration',Migration(operations).tick,10)
            idle_poll('results',results.work,8)
            idle_poll('release',distribution.tick_group_release,4)
            idle_poll('expired',distribution.recover_expired,30)
            automation_threads={sid:(thread,started) for sid,(thread,started) in automation_threads.items() if thread.is_alive()}
            while time.monotonic()>=next_automation and len(automation_threads)<scout_parallelism:
                row=automations.due(exclude=automation_threads)
                if row is None:
                    next_automation=time.monotonic()+4
                    break
                thread=threading.Thread(target=run_automation,args=(row,),daemon=True)
                automation_threads[row.id]=(thread,time.monotonic())
                thread.start()
            idle_poll('private',PrivateBot(operations).tick,4)
            if time.monotonic() >= next_background:
                Billing(platform).tick()
                notifications.tick()
                operations.storage.retire_published_photos()
                if scout_thread is None or not scout_thread.is_alive():
                    scout_thread=threading.Thread(target=run_scout,daemon=True)
                    scout_thread.start()
                next_background = time.monotonic() + 10
            if time.monotonic() >= next_cleanup:
                platform.expire_transient()
                Demo(platform).cleanup()
                next_cleanup = time.monotonic() + 60
            monotonic=time.monotonic()
            if monotonic >= next_telemetry:
                active=[started for thread,started in automation_threads.values() if thread.is_alive()]
                worker_status('scout',bool(active),'stalled' if active and monotonic-min(active)>150 else 'running')
                next_telemetry=monotonic+5
            if monotonic>=next_log_cleanup:
                cleanup_logs(platform)
                next_log_cleanup=monotonic+60
            (data_directory() / "worker.heartbeat").touch()
            storage_failures=0
        except GoogleAPICallError:
            storage_failures+=1
            print("Worker aguardando recuperação do emulador.", flush=True)
        stopped.wait(min(60,2**min(storage_failures+1,6)))
    if web_thread:web_thread.join()
    if links_thread:links_thread.join(timeout=3)
    if publication_thread:publication_thread.join(timeout=5)
    for thread in [*(thread for thread,_ in automation_threads.values()),*([scout_thread] if scout_thread else [])]:
        thread.join(timeout=2)
    platform.db.close()
    print('Worker Filiauto encerrado.',flush=True)


if __name__ == "__main__":
    main()
