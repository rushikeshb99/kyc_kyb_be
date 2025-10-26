"""
Import all models here so they can be easily imported elsewhere
Think of this as the table of contents for all your database tables
"""
from app.models.user import User
from app.models.application import Application
from app.models.profile import (
    IndividualProfile, 
    BusinessProfile, 
    BeneficialOwner, 
    AuthorizedRepresentative
)