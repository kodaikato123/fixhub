from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import DormRule
from .forms import DormRuleForm

@login_required
def rule_list(request):
    rules = DormRule.objects.all().order_by('-created_at')
    return render(request, 'dorm_rules/rule_list.html', {'rules': rules})

@login_required
def rule_create(request):
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can add dorm rules.")
        return redirect('dorm_rules:rule_list')
    if request.method == 'POST':
        form = DormRuleForm(request.POST)
        if form.is_valid():
            rule = form.save(commit=False)
            rule.created_by = request.user
            rule.save()
            messages.success(request, "Dorm rule added successfully!")
            return redirect('dorm_rules:rule_list')
    else:
        form = DormRuleForm()
    return render(request, 'dorm_rules/rule_form.html', {'form': form, 'is_edit': False})

@login_required
def rule_edit(request, pk):
    rule = get_object_or_404(DormRule, pk=pk)
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can edit dorm rules.")
        return redirect('dorm_rules:rule_list')
    if request.method == 'POST':
        form = DormRuleForm(request.POST, instance=rule)
        if form.is_valid():
            form.save()
            messages.success(request, "Dorm rule updated successfully!")
            return redirect('dorm_rules:rule_list')
    else:
        form = DormRuleForm(instance=rule)
    return render(request, 'dorm_rules/rule_form.html', {'form': form, 'is_edit': True})

@login_required
def rule_delete(request, pk):
    rule = get_object_or_404(DormRule, pk=pk)
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can delete dorm rules.")
        return redirect('dorm_rules:rule_list')
    if request.method == 'POST':
        rule.delete()
        messages.success(request, "Dorm rule deleted.")
        return redirect('dorm_rules:rule_list')
    return render(request, 'dorm_rules/rule_confirm_delete.html', {'rule': rule})
