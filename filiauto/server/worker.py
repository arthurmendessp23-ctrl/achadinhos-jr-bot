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


def main():
    profile = load_profile()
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
    calendar_ready = False
    results = Results(operations)
    notifications = Notifications(operations)
    automation_threads = {}
    dispatch_threads = []
    last_dispatch = 0
    scout_thread = None
    links_thread = None
    recent_manual = True
    automations = Automations(operations)
    distribution = Distribution(operations, transport=web_runner.dispatch if web_runner else None)
    schedules_ready = False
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

    def run_dispatch(prefer_manual):
        nonlocal last_dispatch
        try:
            if distribution.tick(recent_manual=prefer_manual):last_dispatch=time.monotonic()
        except (GoogleAPICallError,sqlite3.Error):
            print('Fila aguardando recuperação do armazenamento.',flush=True)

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
            try:
                operations.search.work()
            except sqlite3.Error:
                print('Índice de busca aguardando recuperação; dados canônicos preservados.',flush=True)
            operations.process_one()
            if links_thread is None or not links_thread.is_alive():
                links_thread=threading.Thread(target=run_links,daemon=True)
                links_thread.start()
            Demo(platform).tick()
            if not calendar_ready:calendar_ready = Calendar(operations).migrate()
            Imports(operations).tick()
            Migration(operations).tick()
            results.work()
            distribution.tick_group_release()
            dispatch_threads=[(thread,started) for thread,started in dispatch_threads if thread.is_alive()]
            if len(dispatch_threads)<2:
                thread=threading.Thread(target=run_dispatch,args=(recent_manual,),daemon=True)
                thread.start()
                dispatch_threads.append((thread,time.monotonic()))
                recent_manual=not recent_manual
            automation_threads={sid:(thread,started) for sid,(thread,started) in automation_threads.items() if thread.is_alive()}
            while len(automation_threads)<2:
                row=automations.due(exclude=automation_threads)
                if row is None:break
                thread=threading.Thread(target=run_automation,args=(row,),daemon=True)
                automation_threads[row.id]=(thread,time.monotonic())
                thread.start()
            PrivateBot(operations).tick()
            if time.monotonic() >= next_background:
                Billing(platform).tick()
                notifications.tick()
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
                for name,threads,limit in [('scout',list(automation_threads.values()),150),('dispatch',dispatch_threads,120)]:
                    active=[started for thread,started in threads if thread.is_alive()]
                    working=bool(active) if name=='scout' else monotonic-last_dispatch<10 or any(monotonic-started>5 for started in active)
                    worker_status(name,working,'stalled' if active and monotonic-min(active)>limit else 'running')
                next_telemetry=monotonic+5
            if monotonic>=next_log_cleanup:
                cleanup_logs(platform)
                next_log_cleanup=monotonic+60
            (data_directory() / "worker.heartbeat").touch()
        except GoogleAPICallError:
            print("Worker aguardando recuperação do emulador.", flush=True)
        stopped.wait(2)
    if web_thread:web_thread.join()
    if links_thread:links_thread.join(timeout=3)
    for thread in [*(thread for thread,_ in automation_threads.values()),*(thread for thread,_ in dispatch_threads),*([scout_thread] if scout_thread else [])]:
        thread.join(timeout=2)
    platform.db.close()


if __name__ == "__main__":
    main()
