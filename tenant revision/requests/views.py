from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Request
from .forms import RequestForm, RequestResponseForm

@login_required
def create_request(request):
    if not request.user.is_tenant:
        messages.error(request, 'Only tenants can create requests.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = RequestForm(request.POST)
        if form.is_valid():
            new_request = form.save(commit=False)
            new_request.tenant = request.user
            new_request.room_number = request.user.room_number
            new_request.save()
            messages.success(request, 'Request submitted successfully!')
            return redirect('requests:list')
    else:
        form = RequestForm()
    
    return render(request, 'requests/create.html', {'form': form})

@login_required
def request_list(request):
    if request.user.is_landlord:
        requests = Request.objects.all()
        pending_count = requests.filter(status='pending').count()
    else:
        requests = request.user.tenant_requests.all()
        pending_count = 0
    
    context = {
        'requests': requests,
        'pending_count': pending_count
    }
    return render(request, 'requests/list.html', context)

@login_required
def request_detail(request, pk):
    req = get_object_or_404(Request, pk=pk)
    
    # Check permissions
    if request.user.is_tenant and req.tenant != request.user:
        messages.error(request, 'You can only view your own requests.')
        return redirect('requests:list')
    
    if request.method == 'POST' and request.user.is_landlord:
        form = RequestResponseForm(request.POST, instance=req)
        if form.is_valid():
            updated_req = form.save(commit=False)
            updated_req.landlord = request.user
            updated_req.response_date = timezone.now()
            updated_req.save()
            
            status_text = "approved" if updated_req.status == 'approved' else "declined"
            messages.success(request, f'Request has been {status_text}.')
            return redirect('requests:list')
    else:
        form = RequestResponseForm(instance=req) if request.user.is_landlord else None
    
    return render(request, 'requests/detail.html', {'request': req, 'form': form})
