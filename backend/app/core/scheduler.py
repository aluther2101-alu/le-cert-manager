import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from ..services.cert_service import CertService
from .database import SessionLocal

logger = logging.getLogger(__name__)

def check_and_renew_certs():
    """
    Background task to check for certificates expiring within 30 days and renew them.
    """
    logger.info("Starting automatic certificate renewal check...")
    db = SessionLocal()
    try:
        service = CertService(db)
        certs = service.get_all_certificates()
        
        now = datetime.utcnow()
        threshold = now + timedelta(days=30)
        
        for cert in certs:
            if cert.expiry_date and cert.expiry_date < threshold:
                logger.info(f"Certificate for {cert.domain} expires soon ({cert.expiry_date}). Renewing...")
                service.renew_certificate(cert.id)
                
    except Exception as e:
        logger.error(f"Error during automatic renewal: {e}")
    finally:
        db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    # Run once a day
    scheduler.add_job(check_and_renew_certs, 'interval', days=1)
    scheduler.start()
    logger.info("Background renewal scheduler started.")
