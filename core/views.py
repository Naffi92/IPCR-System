from django.core.serializers import python
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .decorators import role_required
from .models import (
    Template, TemplateCategory, TemplateGoal, TemplateKRA, TemplateColumn
)
from .forms import (
    TemplateForm, TemplateCategoryForm, TemplateGoalForm, TemplateKRAForm, TemplateColumnForm
)
from .forms import RatingPeriodForm, PositionCategoryWeightForm
from .models import RatingPeriod, PositionCategoryWeight, Position
from django.utils import timezone
from .models import IPCR, IPCRRow
from .models import (
    Template, TemplateCategory, TemplateGoal, TemplateKRA, TemplateColumn,
    RatingPeriod, PositionCategoryWeight, Position, IPCR, IPCRRow, Employee
)
from django.core.exceptions import ObjectDoesNotExist

from .forms import TemplateSelectionForm, TemplateColumnForm
from .models import IPCRRow
from .forms import (
    TemplateForm, TemplateCategoryForm, TemplateGoalForm, TemplateKRAForm, 
    TemplateColumnForm, TemplateColumnEditForm, TemplateSelectionForm, RatingPeriodForm
)
from django.urls import reverse
from django.db.models import Q

# --- HOME & DASHBOARD ---
@login_required
def home(request):
    return render(request, 'core/home.html')

@role_required('HRMO')
def template_dashboard(request):
    templates = Template.objects.all()
    return render(request, 'core/template_dashboard.html', {'templates': templates})

@role_required('HRMO')
def create_template(request):
    if request.method == 'POST':
        form = TemplateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Template created successfully.")
            return redirect('core:template_dashboard')
    else:
        form = TemplateForm()
    return render(request, 'core/template_form.html', {'form': form, 'title': 'Create Template'})

@role_required('HRMO')
def template_detail(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    categories = template.categories.all().order_by('order')
    columns = template.columns.all().order_by('order')
    
    # Calculate remaining weight EXCLUDING Critical Factors
    total_weight = sum(cat.default_weight for cat in categories if not cat.is_critical_factor)
    remaining_weight = 100 - total_weight
    
    context = {
        'template': template,
        'categories': categories,
        'columns': columns,
        'category_form': TemplateCategoryForm(),
        'column_form': TemplateColumnForm(),
        'total_weight': total_weight,
        'remaining_weight': remaining_weight,
    }
    return render(request, 'core/template_detail.html', context)

# --- CATEGORY VIEWS ---
@role_required('HRMO')
def add_category(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    if request.method == 'POST':
        form = TemplateCategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.template = template
            category.save()
            messages.success(request, "Category added.")
    return redirect('core:template_detail', template_id=template.id)

@role_required('HRMO')
def edit_category(request, category_id):
    category = get_object_or_404(TemplateCategory, id=category_id)
    if request.method == 'POST':
        form = TemplateCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated.")
            return redirect('core:template_detail', template_id=category.template.id)
    else:
        form = TemplateCategoryForm(instance=category)
    return render(request, 'core/simple_form.html', {'form': form, 'title': 'Edit Category', 'cancel_url': category.template.id})

@role_required('HRMO')
def delete_category(request, category_id):
    category = get_object_or_404(TemplateCategory, id=category_id)
    template_id = category.template.id
    if request.method == 'POST':
        category.delete()
        messages.success(request, "Category deleted.")
    return redirect('core:template_detail', template_id=template_id)

# --- GOAL VIEWS ---
@role_required('HRMO')
def add_goal(request, category_id):
    category = get_object_or_404(TemplateCategory, id=category_id)
    if request.method == 'POST':
        form = TemplateGoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.category = category
            goal.save()
            messages.success(request, "Goal added.")
    return redirect('core:template_detail', template_id=category.template.id)

@role_required('HRMO')
def delete_goal(request, goal_id):
    goal = get_object_or_404(TemplateGoal, id=goal_id)
    template_id = goal.category.template.id
    if request.method == 'POST':
        goal.delete()
        messages.success(request, "Goal deleted.")
    return redirect('core:template_detail', template_id=template_id)

# --- KRA VIEWS ---
@role_required('HRMO')
def add_kra(request, goal_id):
    goal = get_object_or_404(TemplateGoal, id=goal_id)
    if request.method == 'POST':
        form = TemplateKRAForm(request.POST)
        if form.is_valid():
            kra = form.save(commit=False)
            kra.goal = goal
            kra.save()
            messages.success(request, "KRA added.")
    return redirect('core:template_detail', template_id=goal.category.template.id)

@role_required('HRMO')
def delete_kra(request, kra_id):
    kra = get_object_or_404(TemplateKRA, id=kra_id)
    template_id = kra.goal.category.template.id
    if request.method == 'POST':
        kra.delete()
        messages.success(request, "KRA deleted.")
    return redirect('core:template_detail', template_id=template_id)

# --- COLUMN VIEWS ---
@role_required('HRMO')
def add_column(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    if request.method == 'POST':
        form = TemplateColumnForm(request.POST)
        if form.is_valid():
            column = form.save(commit=False)
            column.template = template
            column.save()
            messages.success(request, "Column added.")
    return redirect('core:template_detail', template_id=template.id)

@role_required('HRMO')
def edit_column(request, column_id):
    column = get_object_or_404(TemplateColumn, id=column_id)
    if request.method == 'POST':
        form = TemplateColumnEditForm(request.POST, instance=column)
        if form.is_valid():
            form.save()
            messages.success(request, "Column updated.")
            return redirect('core:template_detail', template_id=column.template.id)
    else:
        form = TemplateColumnEditForm(instance=column)
    return render(request, 'core/simple_form.html', {'form': form, 'title': 'Edit Column', 'cancel_url': column.template.id})

@role_required('HRMO')
def delete_column(request, column_id):
    column = get_object_or_404(TemplateColumn, id=column_id)
    template_id = column.template.id
    if request.method == 'POST':
        column.delete()
        messages.success(request, "Column deleted.")
    return redirect('core:template_detail', template_id=template_id)

# --- RATING PERIOD VIEWS ---
@role_required('HRMO')
def rating_period_dashboard(request):
    periods = RatingPeriod.objects.all().order_by('-target_start')
    return render(request, 'core/rating_period_dashboard.html', {'periods': periods})

@role_required('HRMO')
def create_rating_period(request):
    if request.method == 'POST':
        form = RatingPeriodForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Rating Period created successfully.")
            return redirect('core:rating_period_dashboard')
    else:
        form = RatingPeriodForm()
    return render(request, 'core/rating_period_form.html', {'form': form, 'title': 'Create Rating Period'})

# --- POSITION MATRIX VIEWS ---
@role_required('HRMO')
def position_matrix(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    # Get all Faculty positions
    positions = Position.objects.filter(type='Faculty')
    categories = template.categories.all()
    
    # We will handle the matrix data in the template using a custom loop
    matrix_data = []
    for pos in positions:
        pos_weights = {}
        for cat in categories:
            weight = PositionCategoryWeight.objects.filter(position=pos, category=cat).first()
            pos_weights[cat.id] = weight.weight_percentage if weight else cat.default_weight
        matrix_data.append({'position': pos, 'weights': pos_weights})
        
    if request.method == 'POST':
        # Save the matrix safely
        for pos in positions:
            for cat in categories:
                field_name = f"weight_{pos.id}_{cat.id}"
                val = request.POST.get(field_name)
                
                # If the user entered a value, convert to float, else default to 0.00
                weight_val = float(val) if val else 0.00
                
                # update_or_create prevents the IntegrityError
                PositionCategoryWeight.objects.update_or_create(
                    position=pos, 
                    category=cat,
                    defaults={'weight_percentage': weight_val}
                )
        messages.success(request, "Position Matrix updated.")
        return redirect('core:template_dashboard')

    context = {
        'template': template,
        'categories': categories,
        'matrix_data': matrix_data,
    }
    return render(request, 'core/position_matrix.html', context)

@login_required
def my_ipcr(request):
    try:
        employee = request.user.employee
    except ObjectDoesNotExist:
        messages.error(request, "Your account is not linked to an Employee profile.")
        return redirect('core:home')

    # Get ALL active rating periods, not just the first one
    active_periods = RatingPeriod.objects.filter(is_active=True).order_by('-target_start')
    
    if not active_periods.exists():
        messages.warning(request, "There is no active rating period.")
        return render(request, 'core/ipcr_unavailable.html')

    # Handle period selection via GET or POST
    selected_period_id = request.POST.get('rating_period') or request.GET.get('period')
    if selected_period_id:
        active_period = active_periods.filter(id=selected_period_id).first()
    else:
        active_period = active_periods.first() # Default to the most recent

    today = timezone.now().date()
    is_target_phase = active_period.target_start <= today <= active_period.target_end
    is_accomplishment_phase = active_period.accomplishment_start <= today <= active_period.accomplishment_end

    ipcr, created = IPCR.objects.get_or_create(
        employee=employee,
        rating_period=active_period,
        defaults={'status': 'Draft'}
    )

    template_form = None
    if not ipcr.template:
        user_type = employee.position.type if employee.position else 'Staff'
        if request.method == 'POST' and 'select_template' in request.POST:
            template_form = TemplateSelectionForm(request.POST, user_type=user_type)
            if template_form.is_valid():
                ipcr.template = template_form.cleaned_data['template']
                ipcr.save()
                messages.success(request, "Template selected successfully.")
                return redirect(f"{request.path}?period={active_period.id}")
        else:
            template_form = TemplateSelectionForm(user_type=user_type)
            
    # Ratee should only see MFO rows
    rows = ipcr.rows.filter(
        kra__isnull=False,
        kra__goal__category__is_critical_factor=False
    ).order_by(
        'kra__goal__category__order', 'kra__goal__category__id',
        'kra__goal__order', 'kra__goal__id',
        'kra__order', 'kra__id'
    )

    # Ratee table should only show Ratee-input, non-CF columns
    all_columns = []
    if ipcr.template:
        all_columns = ipcr.template.columns.filter(is_cf_column=False).order_by('order')

    context = {
        'ipcr': ipcr,
        'active_period': active_period,
        'active_periods': active_periods,
        'is_target_phase': is_target_phase,
        'is_accomplishment_phase': is_accomplishment_phase,
        'template_form': template_form,
        'rows': rows,
        'all_columns': all_columns,
    }
    return render(request, 'core/my_ipcr.html', context)


@login_required
def add_ipcr_row(request, ipcr_id):
    try:
        employee = request.user.employee
    except ObjectDoesNotExist:
        return redirect('core:home')

    # Fetch the EXACT IPCR based on the ID passed in the URL
    ipcr = get_object_or_404(IPCR, id=ipcr_id, employee=employee)

    if ipcr.status not in ['Draft', 'Returned']:
        messages.error(request, "You cannot add targets right now.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    if not ipcr.template:
        messages.error(request, "Please select a Template first.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    all_columns = ipcr.template.columns.all().order_by('order')

    if request.method == 'POST':
        kra_id = request.POST.get('kra_id')
        if not kra_id:
            messages.error(request, "You must select a KRA.")
            return redirect('core:add_ipcr_row', ipcr_id=ipcr.id)
            
        kra = get_object_or_404(TemplateKRA, id=kra_id)
        
        dynamic_data = {}
        for col in all_columns:
            val = request.POST.get(f'col_{col.id}')
            if val:
                dynamic_data[col.name] = val
                
        IPCRRow.objects.create(ipcr=ipcr, kra=kra, dynamic_data=dynamic_data)
        messages.success(request, "Target added successfully.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    # Only show MFO categories to the Ratee
    categories = ipcr.template.categories.filter(is_critical_factor=False).prefetch_related('goals__kras')

    context = {
        'ipcr': ipcr,
        'categories': categories,
        'all_columns': all_columns,
    }
    return render(request, 'core/add_ipcr_row.html', context)

@role_required('HRMO')
def edit_rating_period(request, period_id):
    period = get_object_or_404(RatingPeriod, id=period_id)
    if request.method == 'POST':
        form = RatingPeriodForm(request.POST, instance=period)
        if form.is_valid():
            form.save()
            messages.success(request, "Rating Period updated.")
            return redirect('core:rating_period_dashboard')
    else:
        form = RatingPeriodForm(instance=period)
    return render(request, 'core/rating_period_form.html', {'form': form, 'title': 'Edit Rating Period'})

@role_required('HRMO')
def delete_rating_period(request, period_id):
    period = get_object_or_404(RatingPeriod, id=period_id)
    if request.method == 'POST':
        period.delete()
        messages.success(request, "Rating Period deleted.")
    return redirect('core:rating_period_dashboard')

@role_required('HRMO')
def edit_template(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    if request.method == 'POST':
        form = TemplateForm(request.POST, instance=template)
        if form.is_valid():
            form.save()
            messages.success(request, "Template updated.")
            return redirect('core:template_dashboard')
    else:
        form = TemplateForm(instance=template)
    return render(request, 'core/template_form.html', {'form': form, 'title': 'Edit Template'})

@role_required('HRMO')
def delete_template(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    if request.method == 'POST':
        template.delete()
        messages.success(request, "Template deleted.")
    return redirect('core:template_dashboard')

@login_required
def submit_target(request, ipcr_id):
    """Ratee submits their targets to the Rater."""
    # 1. Define the employee object first!
    try:
        employee = request.user.employee
    except ObjectDoesNotExist:
        return redirect('core:home')

    ipcr = get_object_or_404(IPCR, id=ipcr_id, employee=employee)
    
    if not ipcr.rows.exists():
        messages.error(request, "You cannot submit an empty IPCR.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    # 2. Now check the supervisor
    if not employee.supervisor:
        messages.error(request, "You do not have a supervisor assigned. Please contact HRMO.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")
        
    ipcr.status = 'Target Submitted'
    ipcr.target_approver = employee.supervisor
    ipcr.save()
    messages.success(request, "Your targets have been submitted to your supervisor.")
    return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

@login_required
def delete_ipcr_row(request, row_id):
    row = get_object_or_404(IPCRRow, id=row_id, ipcr__employee=request.user.employee)
    if row.kra and row.kra.goal.category.is_critical_factor:
        messages.error(request, "Critical Factor rows cannot be deleted.")
        return redirect(f"{reverse('core:my_ipcr')}?period={row.ipcr.rating_period.id}")
    if row.ipcr.status not in ['Draft', 'Returned']:
        messages.error(request, "You cannot delete targets after submission.")
    else:
        if request.method == 'POST':
            row.delete()
            messages.success(request, "Target deleted.")
    return redirect(f"{reverse('core:my_ipcr')}?period={row.ipcr.rating_period.id}")

@login_required
def edit_ipcr_row(request, row_id):
    row = get_object_or_404(IPCRRow, id=row_id, ipcr__employee=request.user.employee)
    ipcr = row.ipcr
    
    if ipcr.status not in ['Draft', 'Returned', 'Target Approved', 'Accomplishment Returned']:
        messages.error(request, "You cannot edit targets right now.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    if row.kra and row.kra.goal.category.is_critical_factor:
        messages.error(request, "Critical Factor rows cannot be edited by the Ratee.")
        return redirect(f"{reverse('core:my_ipcr')}?period={row.ipcr.rating_period.id}")

    # Dynamic column filtering
    if ipcr.status in ['Draft', 'Returned']:
        # Ratee only sees Target columns during Draft phase
        all_columns = ipcr.template.columns.filter(phase_availability__in=['Target', 'Both']).order_by('order')
    else:
        # Ratee sees Accomplishment columns during Accomplishment phase
        all_columns = ipcr.template.columns.filter(phase_availability__in=['Accomplishment', 'Both']).order_by('order')

    if request.method == 'POST':
        dynamic_data = row.dynamic_data
        for col in all_columns:
            # SECURITY: Prevent Ratee from submitting Rater columns
            if col.input_by_role == 'Ratee': 
                val = request.POST.get(f'col_{col.id}')
                if val:
                    dynamic_data[col.name] = val
        row.dynamic_data = dynamic_data
        row.save()
        messages.success(request, "Data updated successfully.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    context = {
        'ipcr': ipcr,
        'row': row,
        'all_columns': all_columns,
    }
    return render(request, 'core/edit_ipcr_row.html', context)

# --- RATER DASHBOARD & TARGET REVIEW ---

@role_required('Rater', 'HRMO')
def rater_dashboard(request):
    try:
        employee = request.user.employee
    except ObjectDoesNotExist:
        messages.error(request, "Your account is not linked to an Employee profile.")
        return redirect('core:home')

    # Fetch IPCRs assigned to this employee
    pending_ipcrs = IPCR.objects.filter(
        target_approver=employee, 
        status__in=['Target Submitted']
    ).order_by('-updated_at')
    
    # Check if user is assigned to ANY signatory role
    pending_appraisals = IPCR.objects.filter(
        Q(target_approver=employee) | Q(assessed_by=employee) | Q(recommending_approver=employee) | Q(final_rater=employee), 
        status__in=['Accomplishment Submitted']
    ).distinct().order_by('-updated_at')

    history_ipcrs = IPCR.objects.filter(
        target_approver=employee, 
        status__in=['Target Approved', 'Returned', 'Accomplishment Returned', 'Final Approved'] # <-- ADDED 'Accomplishment Returned'
    ).order_by('-updated_at')

    # IPCRs where the rater is the Final Rater
    final_approvals = IPCR.objects.filter(final_rater=employee, status='Accomplishment Submitted').order_by('-updated_at')

    # DEBUG: Print to terminal so we can see what's happening
    print(f"--- RATER DASHBOARD ---")
    print(f"Rater: {employee.user.username} (Employee ID: {employee.id})")
    print(f"Pending Targets: {pending_ipcrs.count()}")
    print(f"Pending Appraisals: {pending_appraisals.count()}")
    for ipcr in pending_ipcrs:
        print(f"Found IPCR: {ipcr.id} for {ipcr.employee.user.username} with approver ID {ipcr.target_approver.id}")

    context = {
        'pending_ipcrs': pending_ipcrs,
        'pending_appraisals': pending_appraisals,
        'history_ipcrs': history_ipcrs,
        'final_approvals': final_approvals,
    }
    return render(request, 'core/rater_dashboard.html', context)


@role_required('Rater', 'HRMO')
def review_targets(request, ipcr_id):
    ipcr = get_object_or_404(IPCR, id=ipcr_id)

    employee = request.user.employee
    if not request.user.is_superuser and employee not in [
        ipcr.target_approver, ipcr.assessed_by,
        ipcr.recommending_approver, ipcr.final_rater
    ]:
        messages.error(request, "You are not assigned to this IPCR.")
        return redirect('core:rater_dashboard')

    if request.method == 'POST':
        if ipcr.status != 'Target Submitted':
            messages.warning(request, "This IPCR is no longer pending approval.")
            return redirect('core:rater_dashboard')

        action = request.POST.get('action')
        if action == 'approve':
            ipcr.status = 'Target Approved'
            ipcr.rater_comments = request.POST.get('rater_comments', '')
            ipcr.save()
            messages.success(
                request,
                f"Targets for {ipcr.employee.user.get_full_name()} approved. Accomplishment Phase is now open."
            )
        elif action == 'return':
            ipcr.status = 'Returned'
            ipcr.rater_comments = request.POST.get('rater_comments', '')
            ipcr.save()
            messages.warning(
                request,
                f"Targets for {ipcr.employee.user.get_full_name()} returned for revision."
            )
        return redirect('core:rater_dashboard')

    ipcr.rows.filter(kra__isnull=True).delete()

    rows = ipcr.rows.filter(
        kra__isnull=False,
        kra__goal__category__is_critical_factor=False
    ).order_by(
        'kra__goal__category__order', 'kra__goal__category__id',
        'kra__goal__order', 'kra__goal__id',
        'kra__order', 'kra__id'
    )

    all_columns = ipcr.template.columns.all().order_by('order')
    math_result = compute_ipcr_breakdown(ipcr)

    cf_rows = ipcr.rows.filter(
            kra__isnull=False,
            kra__goal__category__is_critical_factor=True
        ).order_by(
            'kra__goal__category__order', 'kra__goal__category__id',
            'kra__goal__order', 'kra__goal__id',
            'kra__order', 'kra__id'
        )

    context = {
        'ipcr': ipcr,
        'rows': rows,
        'all_columns': all_columns,
        'breakdown': math_result['breakdown'],
        'mfo_weighted': math_result['mfo_weighted'],
        'cf_weighted': math_result['cf_weighted'],
        'cf_rows': cf_rows,
    }
    return render(request, 'core/review_targets.html', context)

@login_required
def submit_accomplishment(request, ipcr_id):
    ipcr = get_object_or_404(IPCR, id=ipcr_id, employee=request.user.employee)
    
    if ipcr.status not in ['Target Approved', 'Accomplishment Returned']:
        messages.error(request, "This IPCR is not in the Accomplishment Phase.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    # Strict Validation: Check if all required Ratee columns are filled
    required_columns = ipcr.template.columns.filter(
        input_by_role='Ratee', 
        phase_availability__in=['Accomplishment', 'Both'], 
        is_required=True
    )
    
    for row in ipcr.rows.all():
        for col in required_columns:
            val = row.dynamic_data.get(col.name)
            # Check if the value is None, empty, or just whitespace
            if val is None or str(val).strip() == "":
                messages.error(request, f"Missing required field: '{col.name}' under KRA '{row.kra.name}'. Please fill it out before submitting.")
                return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")
            
    ipcr.status = 'Accomplishment Submitted'
    ipcr.save()
    messages.success(request, "Accomplishments submitted to your Rater for scoring.")
    return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

@login_required
def prepare_accomplishment_submission(request, ipcr_id):
    ipcr = get_object_or_404(IPCR, id=ipcr_id, employee=request.user.employee)
    
    if ipcr.status not in ['Target Approved', 'Accomplishment Returned']:
        messages.error(request, "This IPCR is not in the Accomplishment Phase.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    # Fetch ONLY employees who are in the 'Rater' or 'HRMO' group
    employees = Employee.objects.filter(user__groups__name__in=['Rater', 'HRMO', 'Admin']).exclude(id=request.user.employee.id).distinct()

    if request.method == 'POST':
        # Validate required Ratee fields before submitting
        required_columns = ipcr.template.columns.filter(
            input_by_role='Ratee',
            phase_availability__in=['Accomplishment', 'Both'],
            is_required=True
        )
        for row in ipcr.rows.filter(
            kra__isnull=False,
            kra__goal__category__is_critical_factor=False
        ):
            for col in required_columns:
                val = row.dynamic_data.get(col.name)
                if val is None or str(val).strip() == "":
                    messages.error(
                        request,
                        f"Missing required field: '{col.name}' under KRA '{row.kra.name}'. Please fill it out before submitting."
                    )
                    return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

        # Save the assigned signatories
        ipcr.assessed_by = Employee.objects.get(id=request.POST.get('assessed_by')) if request.POST.get('assessed_by') else None
        ipcr.recommending_approver = Employee.objects.get(id=request.POST.get('recommending_approver')) if request.POST.get('recommending_approver') else None
        ipcr.final_rater = Employee.objects.get(id=request.POST.get('final_rater')) if request.POST.get('final_rater') else None
        
        # Save the roles
        ipcr.assessor_role = request.POST.get('assessor_role')
        ipcr.recommender_role = request.POST.get('recommender_role')
        ipcr.final_rater_role = request.POST.get('final_rater_role')

        ipcr.plus_factor_details = request.POST.get('plus_factor_details', '').strip()

        ipcr.status = 'Accomplishment Submitted'
        ipcr.save()
        
        messages.success(request, "Accomplishments submitted. Signatories have been assigned.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    context = {
        'ipcr': ipcr,
        'employees': employees,
    }
    return render(request, 'core/prepare_accomplishment_submission.html', context)

@role_required('Rater', 'HRMO')
def appraise_ipcr(request, ipcr_id):
    ipcr = get_object_or_404(IPCR, id=ipcr_id)
    ipcr.rows.filter(kra__isnull=True).delete()

    employee = request.user.employee
    if not request.user.is_superuser and employee not in [
        ipcr.target_approver, ipcr.assessed_by,
        ipcr.recommending_approver, ipcr.final_rater
    ]:
        messages.error(request, "You are not assigned to appraise this IPCR.")
        return redirect('core:rater_dashboard')

    if ipcr.status not in ['Accomplishment Submitted', 'Final Approved']:
        messages.warning(request, "This IPCR is not ready for appraisal.")
        return redirect('core:rater_dashboard')

    # Auto-create CF rows for Staff so Rater can score them
    if ipcr.template.evaluation_type == 'Staff':
        cf_kras = TemplateKRA.objects.filter(
            goal__category__template=ipcr.template,
            goal__category__is_critical_factor=True
        )
        for kra in cf_kras:
            IPCRRow.objects.get_or_create(ipcr=ipcr, kra=kra)

    rows = ipcr.rows.filter(kra__isnull=False).order_by(
        'kra__goal__category__order', 'kra__goal__category__id',
        'kra__goal__order', 'kra__goal__id',
        'kra__order', 'kra__id'
    )
    all_columns = ipcr.template.columns.all().order_by('order')
    rater_columns = all_columns.filter(
        input_by_role='Rater',
        phase_availability__in=['Accomplishment', 'Both']
    )

    if request.method == 'POST':
        if ipcr.status == 'Final Approved':
            messages.warning(request, "This IPCR is already Final Approved.")
            return redirect('core:rater_dashboard')

        action = request.POST.get('action')

        if action == 'return':
            ipcr.status = 'Accomplishment Returned'
            ipcr.rater_comments = request.POST.get('rater_comments', '')
            ipcr.save()
            messages.warning(request, "Accomplishments returned to the Ratee for revision.")
            return redirect('core:rater_dashboard')

        # Save Rater inputs
        for row in rows:
            dynamic_data = row.dynamic_data
            for col in rater_columns:
                val = request.POST.get(f'row_{row.id}_col_{col.id}')
                if val is not None and val != "":
                    dynamic_data[col.name] = val
            row.dynamic_data = dynamic_data
            row.save()

        # Save PF rating
        pf_rating_input = request.POST.get('plus_factor_rating', '').strip()
        if ipcr.plus_factor_details and pf_rating_input:
            ipcr.plus_factor_rating = float(pf_rating_input)
        else:
            ipcr.plus_factor_rating = None
        ipcr.save()

        # Shared math helper
        math_result = compute_ipcr_breakdown(ipcr)

        ipcr.mfo_score = math_result['mfo_score']
        ipcr.cf_score = math_result['cf_average']
        ipcr.plus_factor_score = math_result['pf_contribution']
        ipcr.final_rating = math_result['final_rating']
        ipcr.adjectival_rating = math_result['adjectival']
        ipcr.status = 'Final Approved'
        ipcr.save()

        messages.success(
            request,
            f"Appraisal saved. Final Rating: {ipcr.final_rating} ({ipcr.adjectival_rating})"
        )
        return redirect('core:rater_dashboard')

    context = {
        'ipcr': ipcr,
        'rows': rows,
        'all_columns': all_columns,
    }
    return render(request, 'core/appraise_ipcr.html', context)

@login_required
def prepare_submission(request, ipcr_id):
    ipcr = get_object_or_404(IPCR, id=ipcr_id, employee=request.user.employee)
    
    if ipcr.status not in ['Draft', 'Returned']:
        messages.error(request, "This IPCR is not ready for submission.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    # Fetch ONLY employees who are in the 'Rater' or 'HRMO' group
    employees = Employee.objects.filter(user__groups__name__in=['Rater', 'HRMO']).exclude(id=request.user.employee.id)

    if request.method == 'POST':
        target_approver_id = request.POST.get('target_approver')
        
        if not target_approver_id:
            messages.error(request, "You must select an Immediate Supervisor.")
            return redirect('core:prepare_submission', ipcr_id=ipcr.id)

        ipcr.target_approver = Employee.objects.get(id=target_approver_id)
        ipcr.status = 'Target Submitted'
        ipcr.save()
        
        messages.success(request, f"Your IPCR has been submitted to {ipcr.target_approver.user.get_full_name()}.")
        return redirect(f"{reverse('core:my_ipcr')}?period={ipcr.rating_period.id}")

    context = {
        'ipcr': ipcr,
        'employees': employees,
    }
    return render(request, 'core/prepare_submission.html', context)

@role_required('HRMO')
def update_template_weights(request, template_id):
    template = get_object_or_404(Template, id=template_id)
    if request.method == 'POST':
        template.mfo_weight_percentage = request.POST.get('mfo_weight_percentage', template.mfo_weight_percentage)
        template.cf_weight_percentage = request.POST.get('cf_weight_percentage', template.cf_weight_percentage)
        template.pf_weight_percentage = request.POST.get('pf_weight_percentage', template.pf_weight_percentage)
        template.save()
        messages.success(request, "Template weights updated.")
    return redirect('core:template_detail', template_id=template.id)

def compute_ipcr_breakdown(ipcr):
    """
    Shared math helper. Returns dict with breakdown, weighted scores, final rating, adjectival.
    - Faculty: uses Position Matrix ONLY if it covers all MFO categories and totals 100%; else default weights.
    - Staff: uses default weights for MFO categories (sum 100%), CF average, and dynamic MFO/CF/PF weights.
    """
    rows = ipcr.rows.filter(kra__isnull=False).order_by(
        'kra__goal__category__order', 'kra__goal__category__id',
        'kra__goal__order', 'kra__goal__id',
        'kra__order', 'kra__id'
    )
    all_columns = ipcr.template.columns.all().order_by('order')
    employee_position = ipcr.employee.position if ipcr.employee else None
    all_categories = list(ipcr.template.categories.all().order_by('order'))
    mfo_categories = [c for c in all_categories if not c.is_critical_factor]

    # Determine if Position Matrix is valid for this Faculty employee
    use_matrix = False
    if ipcr.template.evaluation_type == 'Faculty' and employee_position and mfo_categories:
        mws = PositionCategoryWeight.objects.filter(
            position=employee_position, category__in=mfo_categories
        )
        if mws.count() == len(mfo_categories):
            total = sum(float(mw.weight_percentage) for mw in mws)
            if abs(total - 100.0) < 0.01:
                use_matrix = True

    total_weighted_mfo = 0
    breakdown = []
    cf_total = 0
    cf_count = 0

    for category in all_categories:
        is_cf = category.is_critical_factor

        if use_matrix and not is_cf:
            mw = PositionCategoryWeight.objects.filter(
                position=employee_position, category=category
            ).first()
            cat_weight = float(mw.weight_percentage) if mw else float(category.default_weight)
        else:
            cat_weight = float(category.default_weight)

        # Which columns count as ratings for this category
        if is_cf:
            rating_cols = [
                col.name for col in all_columns
                if col.is_cf_column and col.data_type == 'Rating'
            ]
        else:
            rating_cols = [
                col.name for col in all_columns
                if (not col.is_cf_column) and col.is_rating_column and col.data_type == 'Rating'
            ]

        cat_total_kpi_average = 0
        cat_kpi_count = 0

        for row in rows.filter(kra__goal__category=category):
            row_scores = []
            for col_name in rating_cols:
                raw_val = row.dynamic_data.get(col_name)
                if raw_val is not None and str(raw_val).strip() != "":
                    try:
                        val_float = float(raw_val)
                        if val_float > 0:
                            row_scores.append(val_float)
                    except (ValueError, TypeError):
                        pass

            if row_scores:
                kpi_avg = sum(row_scores) / len(row_scores)
                cat_total_kpi_average += kpi_avg
                cat_kpi_count += 1

                if cat_kpi_count > 0:
                    cat_average = round(cat_total_kpi_average / cat_kpi_count, 2)

            if is_cf:
                cf_total += cat_average
                cf_count += 1
                breakdown.append({
                    'category': category.name,
                    'average': cat_average,
                    'weight': 0,
                    'mfo_rating': 0,
                    'is_cf': True,
                })
            else:
                mfo_rating = round(cat_average * (cat_weight / 100), 2)
                total_weighted_mfo += mfo_rating
                breakdown.append({
                    'category': category.name,
                    'average': cat_average,
                    'weight': cat_weight,
                    'mfo_rating': mfo_rating,
                    'is_cf': False,
                })

    cf_average = round(cf_total / cf_count, 2) if cf_count > 0 else 0

    pf_rating = float(ipcr.plus_factor_rating) if ipcr.plus_factor_rating is not None else 0.0
    pf_weight = float(ipcr.template.pf_weight_percentage) / 100
    pf_contribution = pf_rating * pf_weight

    if ipcr.template.evaluation_type == 'Staff':
        mfo_weight = float(ipcr.template.mfo_weight_percentage) / 100
        cf_weight = float(ipcr.template.cf_weight_percentage) / 100
        mfo_weighted = round(total_weighted_mfo * mfo_weight, 2)
        cf_weighted = round(cf_average * cf_weight, 2)
        final_rating = round(mfo_weighted + cf_weighted + pf_contribution, 2)
    else:
        mfo_weighted = round(total_weighted_mfo, 2)
        cf_weighted = 0
        final_rating = round(total_weighted_mfo + pf_contribution, 2)

    adjectival = "No Rating"
    for matrix in ipcr.template.adjectival_ratings.all().order_by('-max_score'):
        if final_rating >= float(matrix.min_score):
            adjectival = matrix.label
            break
    if adjectival == "No Rating":
        if final_rating >= 4.5:
            adjectival = "Outstanding"
        elif final_rating >= 3.5:
            adjectival = "Very Satisfactory"
        elif final_rating >= 2.5:
            adjectival = "Satisfactory"
        elif final_rating >= 1.5:
            adjectival = "Unsatisfactory"
        else:
            adjectival = "Poor"

    return {
        'mfo_score': round(total_weighted_mfo, 2),
        'mfo_weighted': round(mfo_weighted, 2),
        'cf_average': round(cf_average, 2),
        'cf_weighted': round(cf_weighted, 2),
        'pf_contribution': round(pf_contribution, 2),
        'final_rating': round(final_rating, 2),
        'adjectival': adjectival,
        'breakdown': breakdown,
    }