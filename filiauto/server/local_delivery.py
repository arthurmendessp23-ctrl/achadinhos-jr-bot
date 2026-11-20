"""Development-only dispatch authorization; consent is per group, never inferred."""
from .repository import AccessDenied, now
from .group_operation import permits


class DispatchRejected(ValueError):
    """The local gateway confirmed that it did not call the send API."""

    def __init__(self,message,code='unknown'):
        super().__init__(message)
        self.code=code

class DispatchWindowClosed(DispatchRejected):
    """The window closed between reserving the task and calling the transport."""


READ_ONLY_MESSAGE='O WhatsApp informa que este grupo está somente para leitura neste aparelho. Confira a permissão de postar com a conta vinculada.'


def authorize(op, uid, tid, destination, tx=None, *, group_id=None):
    if op.platform.profile.name != 'development':
        raise ValueError('Envio WhatsApp Web disponível somente no desenvolvimento local.')
    config = destination.get('groupConfig', {})
    if destination.get('channel') != 'whatsapp_group' or not config.get('local_sending') or not config.get('consent'):
        raise ValueError('Autorize os envios locais nas configurações deste grupo.')
    from .web_whatsapp import WebWhatsApp
    service = WebWhatsApp(op)
    cid = config.get('connection_id', '')
    connection = service.ref(uid, tid, cid, tx).get(transaction=tx).to_dict() or {}
    if connection.get('provider') != 'whatsapp_web':raise AccessDenied
    state = service.view(tid, cid, connection, include_qr=True)
    address = destination.get('address')
    if state['status'] != 'connected' or not any(g['id'] == address for g in state['groups']):
        raise ValueError('Reconecte o WhatsApp e atualize os grupos antes de enviar.')
    if config.get('external_id') != address:raise AccessDenied
    if group_id:
        from datetime import timedelta
        probe=op.db.collection('tenants').document(tid).collection('destinations').document(group_id).collection(
            'settings').document('whatsappProbe').get(transaction=tx).to_dict() or {}
        if (probe.get('status')=='read_only' and probe.get('revision')==connection['revision']
                and probe.get('at',now()-timedelta(minutes=5))>now()-timedelta(seconds=120)):
            raise DispatchRejected(READ_ONLY_MESSAGE,'read_only')
    return {'key': tid + ':' + cid, 'revision': connection['revision'], 'recipient': address}


def allowed(op, uid, tid, destination, tx=None, *, group_id=None):
    if destination['channel'] == 'simulation':return True
    try:authorize(op, uid, tid, destination, tx,group_id=group_id);return True
    except (ValueError, AccessDenied):return False


def prepare(op, job):
    """Reserve exactly one IPC attempt after canonical revalidation, even across crashes."""
    from google.cloud import firestore
    from .distribution import Distribution
    from .destinations import workflow_settings
    from .operations import identifier
    from .publication_schedule import local_time,open_window
    distribution = Distribution(op)
    uid, tid = job['actor'], job['tenantId']
    op.platform.actor_active(uid)
    ref = op.db.collection('distributionJobs').document(identifier(job['id']))
    @firestore.transactional
    def reserve(tx):
        current = distribution.job(uid, tid, job['id'], True, tx)
        if current.get('state') != 'running' or current.get('fence') != job['fence'] or current.get('dispatchAttemptedAt'):
            raise ValueError('Tentativa já iniciada ou tarefa alterada; não repetir.')
        distribution.automation_guard(uid, tid, current.get('automationId'), tx)
        tenant = op.db.collection('tenants').document(tid)
        dest = distribution.dest.get(uid, tid, current['destinationId'], tx)
        lane=tenant.collection('destinations').document(current['destinationId']).collection('settings').document('dispatch').get(transaction=tx).to_dict() or {}
        if lane.get('jobId')!=job['id'] or lane.get('fence')!=job['fence'] or lane.get('leaseUntil',now())<=now():
            raise ValueError('A reserva de envio deste grupo expirou.')
        connection = authorize(op, uid, tid, dest, tx,group_id=current['destinationId'])
        control = tenant.collection('settings').document('distribution').get(transaction=tx).to_dict() or {}
        manual = not current.get('automationId') and current.get('manualReleased') and (control.get('manualOverride') or bool(dest.get('operationRun') and dest['operationRun']==current.get('manualReleaseKey')))
        offer = tenant.collection('offers').document(current['offerId']).get(transaction=tx).to_dict() or {}
        if not permits(dest,current) or (control.get('paused', True) and not manual) or (not current.get('automationId') and dest.get('manualPaused')) or not distribution.destination_matches(current,dest) or offer.get('updatedAt') != current['offerRevision'] or current['expiresAt'] <= now():
            raise ValueError('Pausa, conteúdo ou autorização alterados antes do envio.')
        if not distribution.dest.check(uid, tid, current['destinationId'], current['offerId'], tx=tx, workflow=current.get('workflow'))['rules_accepted']:raise AccessDenied
        instant=now()
        rules=workflow_settings(dest,current.get('workflow'))
        if not open_window(rules.get('windows',[]),local_time(instant,rules['timezone'])):
            raise DispatchWindowClosed('A janela de publicação fechou antes do envio.','window_closed')
        tx.update(ref, {'dispatchAttemptedAt': instant})
        return {**connection, 'action': 'send', 'request_id': job['id'] + ':' + job['fence'], 'message': current['message']}
    return reserve(op.db.transaction())
