from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import FAQ, Hotline
from django.contrib import messages

@login_required
def faq_list(request):
    category = request.GET.get('category', 'all')
    search = request.GET.get('search', '')
    
    faqs = FAQ.objects.filter(is_active=True)
    
    if category != 'all':
        faqs = faqs.filter(category=category)
    
    if search:
        faqs = faqs.filter(Q(question__icontains=search) | Q(answer__icontains=search))
    
    categories = FAQ.CATEGORY_CHOICES
    
    context = {
        'faqs': faqs,
        'categories': categories,
        'current_category': category,
        'search': search,
    }
    return render(request, 'faqs/faq_list.html', context)

@login_required
def hotlines(request):
    # Handle adding new hotlines (landlords only)
    if request.method == 'POST' and request.user.is_landlord:
        action = request.POST.get('action')
        
        if action == 'add_hotline':
            name = request.POST.get('name')
            phone_number = request.POST.get('phone_number')
            hotline_type = request.POST.get('hotline_type')
            description = request.POST.get('description', '')
            operating_hours = request.POST.get('operating_hours', '')
            is_emergency = request.POST.get('is_emergency') == 'on'
            available_24_7 = request.POST.get('available_24_7') == 'on'
            
            if name and phone_number and hotline_type:
                Hotline.objects.create(
                    name=name,
                    phone_number=phone_number,
                    hotline_type=hotline_type,
                    description=description,
                    operating_hours=operating_hours,
                    is_emergency=is_emergency,
                    available_24_7=available_24_7,
                    is_active=True
                )
                messages.success(request, f'Hotline "{name}" added successfully!')
            else:
                messages.error(request, 'Please fill in all required fields (Name, Phone, Type).')
        
        return redirect('faqs:hotlines')
    
    # Get hotlines to display
    emergency_hotlines = Hotline.objects.filter(is_active=True, is_emergency=True)
    general_hotlines = Hotline.objects.filter(is_active=True, is_emergency=False)
    
    context = {
        'emergency_hotlines': emergency_hotlines,
        'general_hotlines': general_hotlines,
    }
    return render(request, 'faqs/hotlines.html', context)

@login_required
def manage_faqs(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage FAQs.')
        return redirect('faqs:faq_list')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            category = request.POST.get('category')
            question = request.POST.get('question')
            answer = request.POST.get('answer')
            order = request.POST.get('order', 0)
            is_active = request.POST.get('is_active') == 'on'
            
            if category and question and answer:
                FAQ.objects.create(
                    category=category,
                    question=question,
                    answer=answer,
                    order=order,
                    is_active=is_active,
                    created_by=request.user
                )
                messages.success(request, 'FAQ added successfully!')
            else:
                messages.error(request, 'Please fill in all required fields.')
        
        elif action == 'edit':
            faq_id = request.POST.get('faq_id')
            try:
                faq = FAQ.objects.get(id=faq_id)
                faq.category = request.POST.get('category')
                faq.question = request.POST.get('question')
                faq.answer = request.POST.get('answer')
                faq.order = request.POST.get('order', 0)
                faq.is_active = request.POST.get('is_active') == 'on'
                faq.save()
                messages.success(request, 'FAQ updated successfully!')
            except FAQ.DoesNotExist:
                messages.error(request, 'FAQ not found!')
        
        elif action == 'delete':
            faq_id = request.POST.get('faq_id')
            try:
                faq = FAQ.objects.get(id=faq_id)
                faq.delete()
                messages.success(request, 'FAQ deleted successfully!')
            except FAQ.DoesNotExist:
                messages.error(request, 'FAQ not found!')
        
        return redirect('faqs:manage_faqs')
    
    faqs = FAQ.objects.all().order_by('category', 'order')
    return render(request, 'faqs/manage_faqs.html', {'faqs': faqs})

@login_required
def manage_hotlines(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage hotlines.')
        return redirect('faqs:hotlines')
    
    hotlines = Hotline.objects.all().order_by('-is_emergency', 'order')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            name = request.POST.get('name')
            phone_number = request.POST.get('phone_number')
            hotline_type = request.POST.get('hotline_type')
            description = request.POST.get('description', '')
            is_emergency = request.POST.get('is_emergency') == 'on'
            available_24_7 = request.POST.get('available_24_7') == 'on'
            operating_hours = request.POST.get('operating_hours', '')
            
            if name and phone_number and hotline_type:
                Hotline.objects.create(
                    name=name,
                    phone_number=phone_number,
                    hotline_type=hotline_type,
                    description=description,
                    is_emergency=is_emergency,
                    available_24_7=available_24_7,
                    operating_hours=operating_hours
                )
                messages.success(request, f'Hotline "{name}" added successfully!')
            else:
                messages.error(request, 'Please fill in all required fields.')
        
        elif action == 'delete':
            hotline_id = request.POST.get('hotline_id')
            try:
                hotline = Hotline.objects.get(id=hotline_id)
                hotline_name = hotline.name
                hotline.delete()
                messages.success(request, f'Hotline "{hotline_name}" deleted successfully!')
            except Hotline.DoesNotExist:
                messages.error(request, 'Hotline not found!')
        
        return redirect('faqs:manage_hotlines')
    
    context = {
        'hotlines': hotlines,
        'hotline_types': Hotline.HOTLINE_TYPES,
    }
    return render(request, 'faqs/manage_hotlines.html', context)

@login_required
def add_default_hotlines(request):
    """Add default emergency hotlines"""
    if not request.user.is_landlord:
        return redirect('faqs:hotlines')
    
    default_hotlines = [
        {
            'name': 'Emergency Services',
            'phone_number': '911',
            'hotline_type': 'emergency',
            'description': 'General emergency services',
            'is_emergency': True,
            'available_24_7': True,
        },
        {
            'name': 'Fire Department',
            'phone_number': '(02) 426-0219',
            'hotline_type': 'fire',
            'description': 'Fire emergency and rescue services',
            'is_emergency': True,
            'available_24_7': True,
        },
        {
            'name': 'Police',
            'phone_number': '117',
            'hotline_type': 'police',
            'description': 'Police emergency services',
            'is_emergency': True,
            'available_24_7': True,
        },
        {
            'name': 'Medical Emergency',
            'phone_number': '(02) 711-9421',
            'hotline_type': 'medical',
            'description': 'Medical emergency services',
            'is_emergency': True,
            'available_24_7': True,
        },
        {
            'name': 'Dormitory Security',
            'phone_number': '(02) 123-4567',
            'hotline_type': 'security',
            'description': 'Dormitory security desk',
            'is_emergency': False,
            'available_24_7': True,
        },
        {
            'name': 'Maintenance Office',
            'phone_number': '(02) 987-6543',
            'hotline_type': 'maintenance',
            'description': 'General maintenance requests',
            'is_emergency': False,
            'available_24_7': False,
            'operating_hours': '8:00 AM - 5:00 PM, Mon-Fri',
        }
    ]
    
    created_count = 0
    for hotline_data in default_hotlines:
        if not Hotline.objects.filter(name=hotline_data['name']).exists():
            Hotline.objects.create(**hotline_data)
            created_count += 1
    
    if created_count > 0:
        messages.success(request, f'{created_count} default hotlines added successfully!')
    else:
        messages.info(request, 'Default hotlines already exist.')
    
    return redirect('faqs:manage_hotlines')
