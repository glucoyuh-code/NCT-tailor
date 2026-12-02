from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import AlterationTicket


def _name(user):
    return user.get_full_name() or user.get_username()


@transaction.atomic
def confirm_fee(ticket, fee_type, amount, note, user):
    """Nhân viên xác nhận miễn phí / có phí. Có phí thì số tiền phải > 0."""
    ticket = AlterationTicket.objects.select_for_update().get(pk=ticket.pk)
    if ticket.status in (AlterationTicket.STATUS_DELIVERED, AlterationTicket.STATUS_CANCELLED):
        raise ValidationError("Phiếu đã đóng, không đổi phí được nữa.")
    if fee_type == AlterationTicket.FEE_FREE:
        amount = Decimal("0")
    elif fee_type == AlterationTicket.FEE_PAID:
        if amount is None or amount <= 0:
            raise ValidationError("Phiếu có phí cần số tiền lớn hơn 0.")
    else:
        raise ValidationError("Vui lòng chọn Miễn phí hoặc Có phí.")
    ticket.fee_type = fee_type
    ticket.fee_amount = amount
    ticket.fee_note = (note or "").strip()[:255]
    ticket.fee_confirmed_by = user
    ticket.fee_confirmed_by_name = _name(user)
    ticket.fee_confirmed_at = timezone.now()
    ticket.save()
    return ticket


@transaction.atomic
def change_status(ticket, new_status, user):
    ticket = AlterationTicket.objects.select_for_update().get(pk=ticket.pk)
    if new_status not in dict(ticket.next_statuses()):
        raise ValidationError("Không thể chuyển phiếu sang trạng thái này.")
    if new_status == AlterationTicket.STATUS_DELIVERED and ticket.fee_type == AlterationTicket.FEE_PENDING:
        raise ValidationError("Cần xác nhận phí (miễn phí hoặc có phí) trước khi trả đồ cho khách.")
    ticket.status = new_status
    if new_status == AlterationTicket.STATUS_DELIVERED:
        ticket.delivered_at = timezone.now()
    ticket.save()
    return ticket
