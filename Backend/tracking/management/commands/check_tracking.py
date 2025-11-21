from django.core.management.base import BaseCommand
from tracking.models import EmailTracking
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Check email tracking data'

    def handle(self, *args, **options):
        self.stdout.write("🔍 Checking email tracking data...")
        
        # Total records
        total = EmailTracking.objects.count()
        self.stdout.write(f"📊 Total tracking records: {total}")
        
        # Recent records
        recent = EmailTracking.objects.all().order_by('-sent_at')[:5]
        
        self.stdout.write("\n📧 Recent tracking records:")
        for i, track in enumerate(recent, 1):
            self.stdout.write(f"  {i}. Email: {track.email_address}")
            self.stdout.write(f"     Employee ID: {track.employee_id or 'None'}")
            self.stdout.write(f"     Opened: {track.is_opened}")
            self.stdout.write(f"     Clicked: {track.is_clicked}")
            self.stdout.write(f"     Time: {track.sent_at}")
            self.stdout.write("")
        
        # Today's activity
        today = datetime.now().date()
        todays_records = EmailTracking.objects.filter(sent_at__date=today)
        opened_today = todays_records.filter(is_opened=True)
        clicked_today = todays_records.filter(is_clicked=True)
        
        self.stdout.write(f"📅 Today's activity:")
        self.stdout.write(f"   Total sent today: {todays_records.count()}")
        self.stdout.write(f"   Opened today: {opened_today.count()}")
        self.stdout.write(f"   Clicked today: {clicked_today.count()}")
        
        # Check for specific tracking ID from logs
        target_id = "743eeeee-5e31-470d-96d9-daef2eb83efe"
        try:
            specific = EmailTracking.objects.get(tracking_id=target_id)
            self.stdout.write(f"\n🎯 Found tracking ID {target_id}:")
            self.stdout.write(f"   Email: {specific.email_address}")
            self.stdout.write(f"   Employee: {specific.employee_id or 'None'}")
            self.stdout.write(f"   Opened: {specific.is_opened}")
            self.stdout.write(f"   Clicked: {specific.is_clicked}")
        except EmailTracking.DoesNotExist:
            self.stdout.write(f"\n❌ Tracking ID {target_id} not found")
            
        # Check employee data quality
        with_employee_id = EmailTracking.objects.filter(employee_id__isnull=False).exclude(employee_id='')
        self.stdout.write(f"\n👥 Records with employee ID: {with_employee_id.count()}")
        
        if with_employee_id.exists():
            sample_employee = with_employee_id.first()
            self.stdout.write(f"   Sample: {sample_employee.employee_id} - {sample_employee.employee_name or 'No name'}")
        
        self.stdout.write(self.style.SUCCESS("\n✅ Tracking data check complete!"))