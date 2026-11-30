from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from backoffice.models import Customer, ServiceRequest
from inventory.services import order_fabric_usage
from orders.models import TailoringOrder

from .order_forms import TailoringItemFormSet, TailoringOrderForm, TailoringProgressForm


@staff_member_required(login_url='/admin/login/')
def tailoring_order_list(request):
    keyword = request.GET.get('q', '').strip()
    stage = request.GET.get('stage', '').strip()
    status = request.GET.get('status', '').strip()
    queryset = TailoringOrder.objects.select_related('customer', 'service_request').prefetch_related('items')

    if stage in dict(TailoringOrder.STAGE_CHOICES):
        queryset = queryset.filter(stage=stage)
    else:
        stage = ''
    if status in dict(TailoringOrder.STATUS_CHOICES):
        queryset = queryset.filter(status=status)
    else:
        status = ''
    if keyword:
        conditions = (Q(customer__full_name__icontains=keyword)
                      | Q(customer__phone__icontains=keyword))
        if keyword.upper().startswith('DH') and keyword[2:].isdigit():
            conditions |= Q(pk=int(keyword[2:]))
        queryset = queryset.filter(conditions)

    page_obj = Paginator(queryset.order_by('-created_at', '-pk'), 20).get_page(request.GET.get('page'))
    return render(request, 'backoffice/tailoring_orders.html', {
        'orders': page_obj.object_list,
        'page_obj': page_obj,
        'keyword': keyword,
        'selected_stage': stage,
        'selected_status': status,
        'stage_choices': TailoringOrder.STAGE_CHOICES,
        'status_choices': TailoringOrder.STATUS_CHOICES,
        'total_orders': TailoringOrder.objects.count(),
        'active_count': TailoringOrder.objects.filter(status='active').count(),
        'delivered_count': TailoringOrder.objects.filter(status='delivered').count(),
    })


def _measurement_snapshot(customer):
    return {
        field: str(value)
        for field in ('shoulder', 'chest', 'waist', 'sleeve_length', 'shirt_length')
        if (value := getattr(customer, field, None)) is not None
    }


def _order_form_context(form, formset, order=None):
    return {'form': form, 'formset': formset, 'order': order,
            'is_edit': bool(order and order.pk)}


@staff_member_required(login_url='/admin/login/')
def tailoring_order_create(request):
    if request.method == 'POST':
        form = TailoringOrderForm(request.POST)
        draft_order = TailoringOrder()
        formset = TailoringItemFormSet(request.POST, instance=draft_order, prefix='items')
        form_valid, items_valid = form.is_valid(), formset.is_valid()
        if form_valid and items_valid:
            with transaction.atomic():
                order = form.save(commit=False)
                order.measurement_snapshot = _measurement_snapshot(order.customer)
                order.full_clean()
                order.save()
                formset.instance = order
                formset.save()
            messages.success(request, f'Đã tạo đơn {order.order_code}.')
            return redirect('backoffice:tailoring_order_detail', pk=order.pk)
    else:
        initial = {}
        request_id = request.GET.get('request', '')
        customer_id = request.GET.get('customer', '')
        if request_id.isdigit():
            service_request = ServiceRequest.objects.filter(pk=int(request_id)).first()
            if service_request:
                initial = {'service_request': service_request.pk,
                           'customer': service_request.customer_id}
        elif customer_id.isdigit() and Customer.objects.filter(pk=int(customer_id)).exists():
            initial['customer'] = int(customer_id)
        form = TailoringOrderForm(initial=initial)
        formset = TailoringItemFormSet(instance=TailoringOrder(), prefix='items')

    return render(request, 'backoffice/tailoring_order_form.html',
                  _order_form_context(form, formset))


@staff_member_required(login_url='/admin/login/')
def tailoring_order_edit(request, pk):
    order = get_object_or_404(TailoringOrder, pk=pk)
    if request.method == 'POST':
        form = TailoringOrderForm(request.POST, instance=order)
        formset = TailoringItemFormSet(request.POST, instance=order, prefix='items')
        form_valid, items_valid = form.is_valid(), formset.is_valid()
        if form_valid and items_valid:
            with transaction.atomic():
                form.save()
                formset.save()
            messages.success(request, f'Đã cập nhật {order.order_code}.')
            return redirect('backoffice:tailoring_order_detail', pk=order.pk)
    else:
        form = TailoringOrderForm(instance=order)
        formset = TailoringItemFormSet(instance=order, prefix='items')
    return render(request, 'backoffice/tailoring_order_form.html',
                  _order_form_context(form, formset, order))


@staff_member_required(login_url='/admin/login/')
def tailoring_order_detail(request, pk):
    order = get_object_or_404(
        TailoringOrder.objects.select_related('customer', 'service_request').prefetch_related('items__fabric'),
        pk=pk,
    )
    if request.method == 'POST':
        form = TailoringProgressForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Đã cập nhật tiến độ {order.order_code}.')
            return redirect('backoffice:tailoring_order_detail', pk=order.pk)
    else:
        form = TailoringProgressForm(instance=order)

    label_map = {
        'shoulder': 'Rộng vai', 'chest': 'Vòng ngực', 'waist': 'Vòng eo',
        'sleeve_length': 'Dài tay', 'shirt_length': 'Dài áo',
    }
    measurements = [
        {'label': label_map.get(key, key), 'value': value}
        for key, value in (order.measurement_snapshot or {}).items()
    ]
    return render(request, 'backoffice/tailoring_order_detail.html', {
        'order': order,
        'form': form,
        'measurements': measurements,
        'stages': TailoringOrder.STAGE_CHOICES,
        'fabric_usage': order_fabric_usage(order),
        'fabric_movements': order.fabric_movements.select_related('fabric')[:20],
    })
