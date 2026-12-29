from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..services.cert_service import CertService
from ..models.schemas import CertificateRead, CertificateCreate, CertResponse, ChallengeTypeEnum

router = APIRouter(prefix="/certificates", tags=["Certificates"])

@router.get("/", response_model=List[CertificateRead])
async def list_certificates(db: Session = Depends(get_db)):
    """
    Retrieve all managed certificates.
    """
    service = CertService(db)
    return service.get_all_certificates()

@router.post("/", response_model=CertResponse)
async def request_certificate(payload: CertificateCreate, db: Session = Depends(get_db)):
    """
    Request a new Let's Encrypt certificate.
    """
    service = CertService(db)
    try:
        cert = service.create_certificate_request(
            domain=payload.domain, 
            email=payload.email, 
            challenge_type=payload.challenge_type
        )
        return CertResponse(
            success=True, 
            message="Certificate request initiated", 
            data=cert
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Failed to request certificate: {str(e)}"
        )

@router.post("/{cert_id}/renew", response_model=CertResponse)
async def renew_certificate(cert_id: str, db: Session = Depends(get_db)):
    """
    Force renewal of an existing certificate.
    """
    service = CertService(db)
    cert = service.renew_certificate(cert_id)
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    
    return CertResponse(
        success=True, 
        message="Renewal process started", 
        data=cert
    )

@router.post("/{cert_id}/revoke", response_model=CertResponse)
async def revoke_certificate(cert_id: str, db: Session = Depends(get_db)):
    """
    Revoke a certificate.
    """
    service = CertService(db)
    success = service.revoke_certificate(cert_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Failed to revoke certificate"
        )
    
    return CertResponse(
        success=True, 
        message="Certificate revoked successfully", 
        data=None
    )

@router.get("/{cert_id}/download/{file_type}")
async def download_certificate(cert_id: str, file_type: str, db: Session = Depends(get_db)):
    """
    Download the certificate or private key.
    file_type: 'fullchain', 'privkey', or 'combined'
    """
    if file_type not in ["fullchain", "privkey", "combined"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Use 'fullchain', 'privkey', or 'combined'.")
    
    service = CertService(db)
    paths = service.get_certificate_paths(cert_id)
    
    if not paths:
        raise HTTPException(status_code=404, detail="Certificate not found")
    
    file_path = paths.get(file_type)
    
    try:
        print(f"DEBUG: Attempting to serve file: {file_path}")
        return FileResponse(
            path=file_path, 
            filename=f"{file_type}.pem", 
            media_type='application/x-pem-file'
        )
    except Exception as e:
        print(f"DEBUG: Error serving file {file_path}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Could not read certificate file: {str(e)}"
        )
