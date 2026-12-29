import logging
from sqlalchemy.orm import Session
from ..models.certificate import Certificate, CertStatus, ChallengeType
from ..models.account import AcmeAccount
from datetime import datetime, timedelta
import subprocess

logger = logging.getLogger(__name__)

class CertService:
    def __init__(self, db: Session):
        self.db = db

    def get_all_certificates(self):
        return self.db.query(Certificate).all()

    def get_certificate(self, cert_id: str):
        """
        Retrieve a single certificate by its ID.
        """
        return self.db.query(Certificate).filter(Certificate.id == cert_id).first()

    def get_certificate_paths(self, cert_id: str):
        """
        Returns the absolute paths to the certificate, private key, and combined PEM.
        """
        cert = self.get_certificate(cert_id)
        if not cert:
            return None
        
        # Base path as defined in env/config
        base_path = f"/etc/letsencrypt/live/{cert.domain}"
        return {
            "fullchain": f"{base_path}/fullchain.pem",
            "privkey": f"{base_path}/privkey.pem",
            "combined": f"{base_path}/combined.pem"
        }

    def create_combined_pem(self, domain: str) -> bool:
        """
        Combines the private key and fullchain into a single PEM file.
        Useful for tools like stunnel.
        """
        base_path = f"/etc/letsencrypt/live/{domain}"
        privkey_path = f"{base_path}/privkey.pem"
        fullchain_path = f"{base_path}/fullchain.pem"
        combined_path = f"{base_path}/combined.pem"
        
        try:
            with open(privkey_path, 'r') as priv, open(fullchain_path, 'r') as cert:
                # Combine private key and certificate chain
                content = priv.read() + "\n" + cert.read()
            
            with open(combined_path, 'w') as f:
                f.write(content)
            
            logger.info(f"Created combined PEM for {domain} at {combined_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to create combined PEM for {domain}: {e}")
            return False

    def create_certificate_request(self, domain: str, email: str, challenge_type):
        """
        Initializes a certificate request in the database and triggers the ACME process.
        """
        # Convert Pydantic Enum/String to SQLAlchemy Enum member
        # challenge_type might be a string 'http-01' or a ChallengeTypeEnum member
        if isinstance(challenge_type, str):
            val = "HTTP_01" if "http" in challenge_type.lower() else "DNS_01"
            sqla_challenge = ChallengeType[val]
        elif hasattr(challenge_type, 'value'): # Pydantic Enum
            val = "HTTP_01" if "http" in challenge_type.value.lower() else "DNS_01"
            sqla_challenge = ChallengeType[val]
        else:
            sqla_challenge = challenge_type

        # 1. Create record in DB as PENDING
        cert = Certificate(
            domain=domain,
            challenge_type=sqla_challenge,
            status=CertStatus.PENDING
        )
        self.db.add(cert)
        self.db.commit()
        self.db.refresh(cert)

        # 2. Trigger ACME Process
        try:
            success = self._run_certbot_command(domain, email, sqla_challenge)
            if success:
                cert.status = CertStatus.VALID
                cert.expiry_date = datetime.utcnow() + timedelta(days=90)
                self.create_combined_pem(domain)
            else:
                cert.status = CertStatus.FAILED
        except Exception as e:
            logger.error(f"Error requesting certificate for {domain}: {e}")
            cert.status = CertStatus.FAILED
        
        self.db.commit()
        return cert

    def renew_certificate(self, cert_id: str):
        """
        Force renewal of a certificate.
        """
        cert = self.get_certificate(cert_id)
        if not cert:
            return None
        
        cert.status = CertStatus.PENDING
        self.db.commit()

        try:
            success = self._run_certbot_command(cert.domain, "admin@example.com", cert.challenge_type)
            if success:
                cert.status = CertStatus.VALID
                cert.last_renewal = datetime.utcnow()
                cert.expiry_date = datetime.utcnow() + timedelta(days=90)
                self.create_combined_pem(cert.domain)
            else:
                cert.status = CertStatus.FAILED
        except Exception as e:
            logger.error(f"Error renewing certificate {cert_id}: {e}")
            cert.status = CertStatus.FAILED
        
        self.db.commit()
        return cert

    def revoke_certificate(self, cert_id: str) -> bool:
        """
        Revokes a certificate via Certbot.
        """
        cert = self.get_certificate(cert_id)
        if not cert:
            return False
        
        # Path to the certificate file
        cert_path = f"/etc/letsencrypt/live/{cert.domain}/cert.pem"
        
        logger.info(f"Revoking certificate for {cert.domain}")
        cmd = ["certbot", "revoke", "--cert-path", cert_path]
        
        try:
            # Execute revocation
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            logger.info(f"Certbot revoke success: {result.stdout}")
            
            cert.status = CertStatus.REVOKED
            self.db.commit()
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Certbot revoke failed: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error revoking certificate {cert_id}: {e}")
            return False

    def _run_certbot_command(self, domain: str, email: str, challenge_type) -> bool:
        """
        Internal wrapper to call the Certbot CLI.
        """
        # Extract value for CLI command
        challenge_val = challenge_type.value if hasattr(challenge_type, 'value') else str(challenge_type).lower()
        logger.info(f"Running Certbot for {domain} via {challenge_val}")
        
        cmd = ["certbot", "certonly", "--non-interactive", "--agree-tos", "-m", email, "-d", domain]
        
        if "http" in challenge_val.lower():
            cmd.extend(["--standalone"])
        elif "dns" in challenge_val.lower():
            cmd.extend(["--manual"]) # Simplified for now
            
        try:
            # EXECUTE the command for real now
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            logger.info(f"Certbot success: {result.stdout}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Certbot failed: {e.stderr}")
            return False
