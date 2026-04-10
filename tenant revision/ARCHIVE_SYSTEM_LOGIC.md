# Archive System Logic Flow & Database Structure

## 📊 Database Schema for Archive System

### Report Model - Archive Fields

```python
class Report(models.Model):
    # ... existing fields ...
    
    # Archive-specific fields:
    is_archived = models.BooleanField(default=False)
    archived_at = models.DateTimeField(null=True, blank=True)
    archived_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='archived_reports'
    )
    
    def archive(self, user):
        """Archive this report"""
        self.is_archived = True
        self.archived_at = timezone.now()
        self.archived_by = user
        self.save()
```

---

## 🔄 Complete Workflow Diagrams

### 1. Report Creation Flow

```
┌─────────────┐
│   Tenant    │
│ Logs In     │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Clicks "New Report" │
└──────┬──────────────┘
       │
       ▼
┌────────────────────────────┐
│ Fills Form:                │
│ - Problem Description      │
│ - Image (optional)         │
│ - Room (auto-filled)       │
└──────┬─────────────────────┘
       │
       ▼
┌──────────────────┐
│ Submit Report    │
└──────┬───────────┘
       │
       ▼
┌─────────────────────────────────┐
│ Backend Validation:             │
│ ✓ User is tenant                │
│ ✓ Description provided          │
│ ✓ Room number exists            │
└──────┬──────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│ Create Report:                   │
│ - tenant = request.user          │
│ - problem_description = form     │
│ - room_number = user.room_number │
│ - status = 'pending'             │
│ - is_archived = False            │
└──────┬───────────────────────────┘
       │
       ▼
┌──────────────────────────┐
│ Success Message          │
│ Redirect to Reports List │
└──────────────────────────┘
```

---

### 2. Report Lifecycle Flow

```
┌──────────────┐
│   CREATED    │ (status='pending', is_archived=False)
│  (Pending)   │
└──────┬───────┘
       │
       │ Landlord assigns price
       ▼
┌──────────────┐
│   ONGOING    │ (status='ongoing', is_archived=False)
│ (In Progress)│ ← Tenant accepts price
└──────┬───────┘ ← Landlord works on it
       │
       │ Landlord marks complete
       ▼
┌──────────────┐
│   RESOLVED   │ (status='done', is_archived=False)
│   (Done)     │
└──────┬───────┘
       │
       │ Landlord archives (manual or auto)
       ▼
┌──────────────┐
│   ARCHIVED   │ (status='done', is_archived=True)
│  (Archived)  │ ← archived_at = now
└──────┬───────┘ ← archived_by = landlord
       │
       │ Can be restored if needed
       ▼
┌──────────────┐
│  RESTORED    │ (status='done', is_archived=False)
│   (Active)   │ ← Returns to main list
└──────────────┘
```

---

### 3. Archive Process Flow (Detailed)

```
┌──────────────────┐
│ Landlord Views   │
│ Active Reports   │
└────────┬─────────┘
         │
         ▼
    ┌────────┐
    │ Filter │
    │ Status │
    └───┬────┘
        │
        ▼
┌───────────────────┐       ┌──────────────┐
│ Find Completed    │       │ Single       │
│ Report(s)         │◄──────┤ or Bulk?     │
└────────┬──────────┘       └──────────────┘
         │
         ▼
    ┌──────────┐
    │ Click    │
    │ Archive  │
    └────┬─────┘
         │
         ▼
┌─────────────────────┐
│ Confirmation Page   │
│ Shows:              │
│ - Report ID         │
│ - Tenant            │
│ - Problem           │
│ - Current Status    │
└────────┬────────────┘
         │
    ┌────┴─────┐
    │ Confirm? │
    └────┬─────┘
         │
    ┌────┴─────┐
    │   YES    │   NO → Cancel (back to list)
    └────┬─────┘
         │
         ▼
┌────────────────────────┐
│ Execute Archive:       │
│ report.is_archived=True│
│ report.archived_at=now │
│ report.archived_by=user│
│ report.save()          │
└────────┬───────────────┘
         │
         ▼
┌────────────────────────┐
│ Success Message        │
│ Redirect to Reports    │
└────────┬───────────────┘
         │
         ▼
┌────────────────────────┐
│ Report no longer shown │
│ in active list         │
└────────────────────────┘
```

---

### 4. View Archived Reports Flow

```
┌──────────────────┐
│ Landlord Clicks  │
│ "Archived"       │
└────────┬─────────┘
         │
         ▼
┌────────────────────────────┐
│ Load archived_reports view │
│ Query: is_archived=True    │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│ Apply Filters (optional):  │
│ - Status                   │
│ - Tenant                   │
│ - Room                     │
│ - Date Range               │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│ Display Statistics:        │
│ - Total Archived: X        │
│ - Pending: Y               │
│ - Ongoing: Z               │
│ - Completed: W             │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│ Show Table with:           │
│ - Report ID                │
│ - Tenant (or "Deleted")    │
│ - Room Number              │
│ - Problem Description      │
│ - Status Badge             │
│ - Date Posted              │
│ - Archived Date            │
│ - Archived By              │
│ - Action Buttons           │
│   • View                   │
│   • Restore                │
└────────────────────────────┘
```

---

### 5. Restore (Unarchive) Flow

```
┌──────────────────┐
│ In Archived Page │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Click "Restore"  │
│ Button           │
└────────┬─────────┘
         │
         ▼
┌─────────────────────┐
│ Confirmation Page   │
│ Shows:              │
│ - Report Details    │
│ - Archive Info      │
│ - Archived By       │
│ - Archived Date     │
└────────┬────────────┘
         │
    ┌────┴─────┐
    │ Confirm? │
    └────┬─────┘
         │
    ┌────┴─────┐
    │   YES    │   NO → Cancel
    └────┬─────┘
         │
         ▼
┌────────────────────────┐
│ Execute Unarchive:     │
│ report.is_archived=False│
│ report.archived_at=None│
│ report.archived_by=None│
│ report.save()          │
└────────┬───────────────┘
         │
         ▼
┌────────────────────────┐
│ Success Message        │
│ "Report restored"      │
└────────┬───────────────┘
         │
         ▼
┌────────────────────────┐
│ Report now appears in  │
│ active reports list    │
└────────────────────────┘
```

---

## 🗄️ Database Queries Reference

### Get Active Reports (Main List)

```python
# Basic query
reports = Report.objects.filter(is_archived=False)

# With filters
reports = Report.objects.filter(
    is_archived=False,
    status='pending'
).order_by('-date_posted')

# For landlord view
reports = Report.objects.filter(
    is_archived=False
).select_related('tenant', 'landlord')

# For tenant view (only their reports)
reports = Report.objects.filter(
    is_archived=False,
    tenant=request.user
).order_by('-date_posted')
```

### Get Archived Reports

```python
# Basic query
archived = Report.objects.filter(is_archived=True)

# With full details
archived = Report.objects.filter(
    is_archived=True
).select_related('tenant', 'archived_by').order_by('-archived_at')

# With filters
archived = Report.objects.filter(
    is_archived=True,
    status='done',
    archived_at__gte=last_month
)

# Statistics
from django.db.models import Count
stats = Report.objects.filter(
    is_archived=True
).aggregate(
    total=Count('id'),
    pending=Count('id', filter=Q(status='pending')),
    ongoing=Count('id', filter=Q(status='ongoing')),
    done=Count('id', filter=Q(status='done'))
)
```

### Archive Operations

```python
# Archive single report
report = Report.objects.get(pk=report_id)
report.archive(request.user)

# Bulk archive
reports = Report.objects.filter(
    status='done',
    is_archived=False,
    id__in=selected_ids
)
for report in reports:
    report.archive(request.user)

# Auto-archive old completed reports (30+ days)
from datetime import timedelta
cutoff = timezone.now() - timedelta(days=30)
old_reports = Report.objects.filter(
    status='done',
    is_archived=False,
    resolved_at__lte=cutoff
)
for report in old_reports:
    report.archive(landlord_user)
```

### Restore Operations

```python
# Restore single report
report = Report.objects.get(pk=report_id, is_archived=True)
report.is_archived = False
report.archived_at = None
report.archived_by = None
report.save()

# Bulk restore
reports = Report.objects.filter(
    is_archived=True,
    id__in=selected_ids
)
reports.update(
    is_archived=False,
    archived_at=None,
    archived_by=None
)
```

---

## 🔐 Permission Checks

### Who Can Do What?

```python
# Create Report
✓ Tenant only
✗ Landlord cannot create reports for tenants

# View Active Reports
✓ Tenant: their own reports
✓ Landlord: all reports

# Update Report (price, status)
✗ Tenant cannot update
✓ Landlord only

# Archive Report
✗ Tenant cannot archive
✓ Landlord only

# View Archived Reports
✗ Tenant cannot view archive
✓ Landlord only

# Restore Report
✗ Tenant cannot restore
✓ Landlord only
```

### Implementation in Views

```python
# In each view, add permission checks:

@login_required
def archive_report(request, pk):
    # Permission check
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can archive reports.")
        return redirect('reports:report_list')
    
    report = get_object_or_404(Report, pk=pk)
    
    # Additional checks
    if report.is_archived:
        messages.warning(request, "Report already archived.")
        return redirect('reports:report_list')
    
    # Process archive...
```

---

## 📈 Statistics & Analytics

### Archive Page Statistics

```python
context = {
    'total_archived': reports.count(),
    'pending_archived': reports.filter(status='pending').count(),
    'ongoing_archived': reports.filter(status='ongoing').count(),
    'completed_archived': reports.filter(status='done').count(),
    
    # Additional useful stats:
    'archived_today': reports.filter(
        archived_at__date=timezone.now().date()
    ).count(),
    
    'archived_this_week': reports.filter(
        archived_at__gte=timezone.now() - timedelta(days=7)
    ).count(),
    
    'archived_this_month': reports.filter(
        archived_at__gte=timezone.now() - timedelta(days=30)
    ).count(),
}
```

---

## 🧪 Testing Scenarios

### Test Case 1: Archive Completed Report
```
1. Login as landlord
2. Navigate to reports list
3. Find report with status='done'
4. Click "Archive" button
5. Confirm on confirmation page
6. Verify success message
7. Verify report not in active list
8. Navigate to archived reports
9. Verify report appears there
```

### Test Case 2: Restore Archived Report
```
1. Login as landlord
2. Navigate to archived reports
3. Find archived report
4. Click "Restore" button
5. Confirm restoration
6. Verify success message
7. Verify report not in archive
8. Navigate to active reports
9. Verify report appears there
```

### Test Case 3: Bulk Archive
```
1. Login as landlord
2. Navigate to reports list
3. Select multiple reports (checkboxes)
4. Click "Archive Selected"
5. Verify all selected archived
6. Check archived reports page
7. Verify all appear there
```

### Test Case 4: Archive Filters
```
1. Login as landlord
2. Navigate to archived reports
3. Test status filter
4. Test tenant search
5. Test room filter
6. Test date range filter
7. Verify correct results
```

---

## 🚨 Error Handling

### Common Errors & Solutions

```python
# Error 1: Report not found
try:
    report = Report.objects.get(pk=pk)
except Report.DoesNotExist:
    messages.error(request, 'Report not found.')
    return redirect('reports:report_list')

# Error 2: Already archived
if report.is_archived:
    messages.warning(request, 'Report already archived.')
    return redirect('reports:report_list')

# Error 3: Permission denied
if not request.user.is_landlord:
    messages.error(request, 'Permission denied.')
    return redirect('accounts:dashboard')

# Error 4: Invalid bulk selection
report_ids = request.POST.getlist('report_ids')
if not report_ids:
    messages.error(request, 'No reports selected.')
    return redirect('reports:report_list')
```

---

## 📱 UI/UX Considerations

### Button States

```html
<!-- Active Report (status='done') -->
<button class="btn btn-warning">
    <i class="fas fa-archive"></i> Archive
</button>

<!-- Active Report (status='pending' or 'ongoing') -->
<button class="btn btn-warning" disabled title="Complete report first">
    <i class="fas fa-archive"></i> Archive
</button>

<!-- Archived Report -->
<button class="btn btn-success">
    <i class="fas fa-undo"></i> Restore
</button>
```

### Visual Indicators

```html
<!-- Report status badges -->
<span class="badge bg-warning">Pending</span>
<span class="badge bg-info">Ongoing</span>
<span class="badge bg-success">Done</span>

<!-- Archive indicator -->
<span class="badge bg-secondary">
    <i class="fas fa-archive"></i> Archived
</span>

<!-- Deleted user indicator -->
<span class="text-muted">
    <em>Deleted User</em>
</span>
```

---

## 🔄 Integration Points

### With Other Modules

```python
# Analytics module
def get_report_analytics():
    return {
        'active_reports': Report.objects.filter(is_archived=False).count(),
        'archived_reports': Report.objects.filter(is_archived=True).count(),
        'completion_rate': calculate_completion_rate(),
    }

# Dashboard module
def landlord_dashboard_stats():
    return {
        'pending': Report.objects.filter(
            is_archived=False, status='pending'
        ).count(),
        'recently_archived': Report.objects.filter(
            is_archived=True,
            archived_at__gte=timezone.now() - timedelta(days=7)
        ).count(),
    }

# Notification module
def notify_on_archive(report):
    if report.tenant:
        send_notification(
            user=report.tenant,
            message=f"Your report #{report.id} has been archived."
        )
```

---

**End of Archive System Documentation**
