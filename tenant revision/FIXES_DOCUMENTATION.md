# System Issues Analysis & Fixes Documentation

## Date: January 17, 2026
## Project: Dormitory Management System

---

## 🔍 Issues Identified & Fixed

### Issue 1: FAQ Creation Error ❌ → ✅ FIXED
**Location:** `faqs/views.py:89-96`

**Problem:**
- FAQ model requires `created_by` field (ForeignKey to User)
- The `manage_faqs` view was creating FAQs without setting this required field
- Result: `IntegrityError` when landlords try to add FAQs

**Root Cause:**
```python
# OLD CODE (BROKEN)
FAQ.objects.create(
    category=category,
    question=question,
    answer=answer,
    order=order,
    is_active=is_active
    # MISSING: created_by field!
)
```

**Fix Applied:**
```python
# NEW CODE (FIXED)
FAQ.objects.create(
    category=category,
    question=question,
    answer=answer,
    order=order,
    is_active=is_active,
    created_by=request.user  # ✓ Added
)
```

---

### Issue 2: Report Submission Error ❌ → ✅ FIXED
**Location:** `reports/views.py:376`

**Problem:**
- `create_combined` view was trying to set a non-existent `title` field on Report model
- Report model only has `problem_description` field, not `title`
- Result: `AttributeError` when submitting reports via combined form

**Root Cause:**
```python
# OLD CODE (BROKEN)
report = Report.objects.create(
    tenant=request.user,
    title=title,  # ❌ Field doesn't exist
    description=description,  # ❌ Wrong field name
    problem_description=description,
    room_number=room_number,
    image=image,
    status='pending'
)
```

**Fix Applied:**
```python
# NEW CODE (FIXED)
report = Report.objects.create(
    tenant=request.user,
    problem_description=description,  # ✓ Correct field
    room_number=room_number,
    image=image,
    status='pending'
)
```

---

### Issue 3: User Deletion Cascade Errors ❌ → ✅ FIXED
**Location:** `reports/models.py:12-16`

**Problem:**
- When a tenant account is deleted, all their reports are CASCADE deleted
- This causes data loss and potential integrity errors if landlord is viewing report
- Historical data is lost when users are removed
- Errors occur when trying to access reports after user deletion

**Root Cause:**
```python
# OLD CODE (BROKEN)
tenant = models.ForeignKey(
    settings.AUTH_USER_MODEL, 
    on_delete=models.CASCADE,  # ❌ Deletes all reports
    related_name='tenant_reports'
)
```

**Fix Applied:**
```python
# NEW CODE (FIXED)
tenant = models.ForeignKey(
    settings.AUTH_USER_MODEL, 
    on_delete=models.SET_NULL,  # ✓ Keeps reports, sets tenant to NULL
    null=True,  # ✓ Allow null values
    blank=True,  # ✓ Allow blank in forms
    related_name='tenant_reports'
)
```

**Migration Required:**
A migration file has been created: `reports/migrations/9999_fix_tenant_cascade.py`

---

### Issue 4: No Archive System ❌ → ✅ IMPLEMENTED
**Location:** Multiple files

**Problem:**
- All reports (pending, ongoing, done) show in main list forever
- No way to separate completed/resolved reports
- Dashboard becomes cluttered with old reports
- No clear workflow for report lifecycle management

**Solution Implemented:**

#### Backend Changes:

1. **Enhanced Archive View** (`reports/views.py`)
   - Added comprehensive filtering for archived reports
   - Statistics dashboard for archived items
   - Date-based filtering (today, week, month)
   - Status and tenant search capabilities

2. **New Bulk Archive Feature** (`reports/views.py`)
   - Archive multiple reports at once
   - Efficient batch processing
   - Proper permission checks

3. **Unarchive Functionality** (`reports/views.py`)
   - Restore archived reports to active list
   - Clears archive metadata
   - Confirmation workflow

4. **Updated URLs** (`reports/urls.py`)
   - `/reports/archived/` - View all archived reports
   - `/reports/<id>/archive/` - Archive single report
   - `/reports/<id>/unarchive/` - Restore archived report
   - `/reports/bulk-archive/` - Bulk archive multiple reports

#### Frontend Templates Created:

1. **archived_reports.html**
   - Dedicated page for viewing archived reports
   - Filter by status, tenant, room, date
   - Statistics cards showing counts
   - Restore functionality for each report
   - Clean, responsive design

2. **archive_confirm.html**
   - Confirmation page before archiving
   - Shows full report details
   - Prevents accidental archives
   - Cancel option

3. **unarchive_confirm.html**
   - Confirmation page before restoring
   - Shows archive metadata
   - Safe restoration workflow

---

## 🎯 How the Archive System Works

### For Landlords:

**1. Archive a Report:**
- Navigate to Reports List
- Find completed/resolved report
- Click "Archive" button
- Confirm on confirmation page
- Report moves to Archive

**2. View Archived Reports:**
- Click "Archived Reports" link in navigation
- See all archived reports with filters
- View statistics (total, pending, ongoing, done)
- Filter by status, tenant, room, date

**3. Restore a Report:**
- Go to Archived Reports page
- Find report to restore
- Click "Restore" button
- Confirm restoration
- Report returns to active list

**4. Bulk Archive:**
- Select multiple reports (checkbox)
- Click "Archive Selected"
- All selected reports move to archive

### Database Structure:

```python
# Report Model Fields (relevant to archive):
is_archived = models.BooleanField(default=False)
archived_at = models.DateTimeField(null=True, blank=True)
archived_by = models.ForeignKey(User, null=True, blank=True)

# Archive Method:
def archive(self, user):
    self.is_archived = True
    self.archived_at = timezone.now()
    self.archived_by = user
    self.save()
```

---

## 🚀 Deployment Steps

### 1. Apply Database Migrations

```bash
# Create migrations for model changes
python manage.py makemigrations reports

# Apply migrations
python manage.py migrate reports

# If there's a specific migration file issue, run:
python manage.py migrate reports 9999_fix_tenant_cascade
```

### 2. Verify Changes

```bash
# Check if migrations applied successfully
python manage.py showmigrations reports

# Test FAQ creation (as landlord)
# Test report submission (as tenant)
# Test archive functionality (as landlord)
```

### 3. Update Navigation (Optional)

Add link to archived reports in your base template or dashboard:

```html
{% if user.is_landlord %}
    <a href="{% url 'reports:archived_reports' %}" class="nav-link">
        <i class="fas fa-archive"></i> Archived Reports
    </a>
{% endif %}
```

---

## 🔧 Additional Recommendations

### 1. Add Auto-Archive for Old Completed Reports

Create a management command to auto-archive reports that have been "done" for 30+ days:

```python
# reports/management/commands/auto_archive_reports.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from reports.models import Report
from accounts.models import User

class Command(BaseCommand):
    help = 'Auto-archive reports that have been completed for 30+ days'
    
    def handle(self, *args, **options):
        cutoff_date = timezone.now() - timedelta(days=30)
        
        # Get system/landlord user for archived_by
        landlord = User.objects.filter(is_landlord=True).first()
        
        old_reports = Report.objects.filter(
            status='done',
            resolved_at__lte=cutoff_date,
            is_archived=False
        )
        
        count = 0
        for report in old_reports:
            report.archive(landlord)
            count += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully archived {count} old reports')
        )
```

Run with: `python manage.py auto_archive_reports`

### 2. Add Archive Button to Report List Template

Update `templates/reports/report_list.html` to show archive button for each report:

```html
{% if user.is_landlord and report.status == 'done' %}
    <form method="post" action="{% url 'reports:archive_report' report.id %}" style="display:inline;">
        {% csrf_token %}
        <button type="submit" class="btn btn-sm btn-warning" 
                onclick="return confirm('Archive this report?')">
            <i class="fas fa-archive"></i> Archive
        </button>
    </form>
{% endif %}
```

### 3. Add Validation for Tenant Deletion

In `accounts/models.py` or `accounts/views.py`, add warning before deleting tenants with active reports:

```python
def delete_tenant(request, user_id):
    tenant = get_object_or_404(User, id=user_id, role='tenant')
    
    # Check for active reports
    active_reports = tenant.tenant_reports.filter(is_archived=False).count()
    
    if active_reports > 0:
        messages.warning(
            request, 
            f'This tenant has {active_reports} active report(s). '
            'Please archive or resolve them first.'
        )
        return redirect('accounts:tenant_list')
    
    tenant.delete()
    messages.success(request, 'Tenant deleted successfully.')
    return redirect('accounts:tenant_list')
```

### 4. Error Logging

Add logging to catch and track errors:

```python
import logging
logger = logging.getLogger(__name__)

# In views:
try:
    report = Report.objects.create(...)
except Exception as e:
    logger.error(f"Report creation failed: {str(e)}", exc_info=True)
    messages.error(request, "An error occurred. Please try again.")
```

---

## 📊 Testing Checklist

### FAQ System:
- [ ] Landlord can create FAQ
- [ ] FAQ appears in FAQ list
- [ ] FAQ can be edited
- [ ] FAQ can be deleted
- [ ] Category filtering works

### Report System:
- [ ] Tenant can submit report
- [ ] Report appears in list
- [ ] Landlord can update report
- [ ] Price negotiation works
- [ ] Report detail view accessible

### Archive System:
- [ ] Landlord can archive report
- [ ] Archived reports don't show in main list
- [ ] Archived reports page accessible
- [ ] Filters work on archive page
- [ ] Statistics display correctly
- [ ] Reports can be restored
- [ ] Bulk archive works

### User Deletion:
- [ ] Delete tenant account
- [ ] Reports remain in system
- [ ] Reports show "Deleted User" for tenant
- [ ] No errors when viewing old reports

---

## 🐛 Common Issues & Solutions

### Issue: Migration conflicts
**Solution:** 
```bash
python manage.py migrate reports --fake-initial
python manage.py migrate reports
```

### Issue: Tenant field shows error after migration
**Solution:**
```bash
# In Django shell
python manage.py shell
from reports.models import Report
Report.objects.filter(tenant__isnull=True).update(room_number='N/A')
```

### Issue: Archive button not showing
**Solution:** Check if user `is_landlord` is True and templates are updated

---

## 📝 Summary of Files Changed

### Modified Files:
1. ✅ `reports/models.py` - Fixed tenant CASCADE deletion
2. ✅ `reports/views.py` - Fixed create_combined, enhanced archive system
3. ✅ `reports/urls.py` - Added archive/unarchive routes
4. ✅ `faqs/views.py` - Fixed FAQ creation

### New Files Created:
5. ✅ `templates/reports/archived_reports.html` - Archive page
6. ✅ `templates/reports/archive_confirm.html` - Archive confirmation
7. ✅ `templates/reports/unarchive_confirm.html` - Restore confirmation
8. ✅ `reports/migrations/9999_fix_tenant_cascade.py` - Database migration

---

## 💡 Key Improvements

1. **Data Integrity:** Reports are preserved even when users are deleted
2. **Better Organization:** Completed reports can be archived separately
3. **Error Prevention:** Required fields are now properly set
4. **User Experience:** Clean separation of active vs archived reports
5. **Flexibility:** Reports can be restored if needed
6. **Scalability:** Bulk operations supported for efficiency

---

## 🔗 Next Steps

1. Run migrations: `python manage.py migrate reports`
2. Test FAQ creation as landlord
3. Test report submission as tenant
4. Test archive workflow as landlord
5. Test user deletion workflow
6. Update navigation to include archive link
7. Consider adding auto-archive scheduled task
8. Add proper error logging

---

## 📞 Support Notes

If issues persist:
1. Check server logs for detailed error messages
2. Verify database migrations applied successfully
3. Clear browser cache and cookies
4. Restart Django development server
5. Check user permissions and roles

---

**End of Documentation**
