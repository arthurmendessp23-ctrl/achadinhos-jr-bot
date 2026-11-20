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
    calendar_ready = False
    results = Results(operations)
    notifications = Notifications(operations)
    automation_thread = None
    links_thread = None
    recent_manual = True
    legacy_quota_checked = False
    def run_links():
        try:
            Links(operations).tick()
        except (GoogleAPICallError,sqlite3.Error):
            print('Leitura de links aguardando recuperação do armazenamento.',flush=True)

    def run_automation():
        nonlocal legacy_quota_checked
        try:
            automations = Automations(operations)
            if not legacy_quota_checked:
                automations.restore_legacy_group_quota()
                legacy_quota_checked = True
            automations.tick()
            Scout(operations).tick()
        except (GoogleAPICallError,ValueError,AccessDenied,sqlite3.Error):
            print('Automação aguardando recuperação ou revisão; nenhum transporte real disponível.',flush=True)
    while not stopped.is_set():
        try:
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
            distribution=Distribution(operations,transport=web_runner.dispatch if web_runner else None)
            distribution.tick_group_release()
            distribution.tick(recent_manual=recent_manual)
            recent_manual=not recent_manual
            PrivateBot(operations).tick()
            if time.monotonic() >= next_background:
                Billing(platform).tick()
                notifications.tick()
                if automation_thread is None or not automation_thread.is_alive():
                    automation_thread=threading.Thread(target=run_automation,daemon=True)
                    automation_thread.start()
                next_background = time.monotonic() + 10
            if time.monotonic() >= next_cleanup:
                platform.expire_transient()
                Demo(platform).cleanup()
                next_cleanup = time.monotonic() + 60
            (data_directory() / "worker.heartbeat").touch()
        except GoogleAPICallError:
            print("Worker aguardando recuperação do emulador.", flush=True)
        stopped.wait(2)
    if web_thread:web_thread.join()
    if links_thread:links_thread.join(timeout=3)
    platform.db.close()


if __name__ == "__main__":
    main()
