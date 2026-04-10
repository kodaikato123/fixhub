from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def view_rules(request):
    return render(request, 'rules/view.html')
