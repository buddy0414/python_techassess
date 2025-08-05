"""
Customer Management API endpoints for Individual and Corporate customers
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date
from ..config import BuckzyConfig
from ..exceptions import BuckzyValidationError


class CustomersAPI:
    """API for managing customers (Individual and Corporate)"""
    
    def __init__(self, client):
        """
        Initialize Customers API
        
        Args:
            client: BuckzyClient instance
        """
        self.client = client
    
    def list_customers(
        self,
        customer_type: Optional[str] = None,
        status: Optional[str] = None,
        country: Optional[str] = None,
        created_from: Optional[Union[str, datetime, date]] = None,
        created_to: Optional[Union[str, datetime, date]] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List customers with optional filters
        
        Args:
            customer_type: Filter by customer type ('individual', 'corporate')
            status: Filter by status ('active', 'inactive', 'pending', 'suspended')
            country: Filter by country code (ISO 3166-1 alpha-2)
            created_from: Filter by creation date from
            created_to: Filter by creation date to
            limit: Number of customers to return (max 100)
            offset: Number of customers to skip
        
        Returns:
            List of customers
        """
        params = {
            "limit": min(limit, 100),
            "offset": offset
        }
        
        if customer_type:
            if customer_type not in ['individual', 'corporate']:
                raise BuckzyValidationError("customer_type must be 'individual' or 'corporate'")
            params["customer_type"] = customer_type
        
        if status:
            params["status"] = status
        if country:
            params["country"] = country
        if created_from:
            params["created_from"] = self._format_date(created_from)
        if created_to:
            params["created_to"] = self._format_date(created_to)
        
        endpoint = BuckzyConfig.get_endpoint("customers")
        return self.client.get(endpoint, params=params)
    
    def get_customer(self, customer_id: str) -> Dict[str, Any]:
        """
        Get customer details by ID
        
        Args:
            customer_id: Customer ID
        
        Returns:
            Customer details
        """
        endpoint = BuckzyConfig.get_endpoint("customer_by_id", customer_id=customer_id)
        return self.client.get(endpoint)
    
    def create_individual_customer(
        self,
        first_name: str,
        last_name: str,
        email: str,
        phone: str,
        date_of_birth: Union[str, date],
        nationality: str,
        address: Dict[str, str],
        identification: Dict[str, str],
        employment_info: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create an individual customer
        
        Args:
            first_name: First name
            last_name: Last name
            email: Email address
            phone: Phone number (with country code)
            date_of_birth: Date of birth (YYYY-MM-DD or date object)
            nationality: Nationality (ISO 3166-1 alpha-2 country code)
            address: Address dictionary with keys:
                - street1: Street address line 1
                - street2: Street address line 2 (optional)
                - city: City
                - state: State/Province
                - postal_code: Postal/ZIP code
                - country: Country code (ISO 3166-1 alpha-2)
            identification: Identification document with keys:
                - type: Document type ('passport', 'driver_license', 'national_id')
                - number: Document number
                - issuing_country: Issuing country code
                - expiry_date: Expiry date (YYYY-MM-DD)
            employment_info: Employment information (optional) with keys:
                - employer_name: Employer name
                - job_title: Job title
                - employment_status: Employment status
                - monthly_income: Monthly income
            metadata: Additional metadata
        
        Returns:
            Created customer information
        """
        # Validate required address fields
        required_address_fields = ['street1', 'city', 'state', 'postal_code', 'country']
        for field in required_address_fields:
            if field not in address:
                raise BuckzyValidationError(f"Address field '{field}' is required")
        
        # Validate identification
        required_id_fields = ['type', 'number', 'issuing_country', 'expiry_date']
        for field in required_id_fields:
            if field not in identification:
                raise BuckzyValidationError(f"Identification field '{field}' is required")
        
        if identification['type'] not in ['passport', 'driver_license', 'national_id']:
            raise BuckzyValidationError("Identification type must be 'passport', 'driver_license', or 'national_id'")
        
        data = {
            "customer_type": "individual",
            "personal_info": {
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "phone": phone,
                "date_of_birth": self._format_date(date_of_birth),
                "nationality": nationality
            },
            "address": address,
            "identification": {
                "type": identification['type'],
                "number": identification['number'],
                "issuing_country": identification['issuing_country'],
                "expiry_date": self._format_date(identification['expiry_date'])
            }
        }
        
        if employment_info:
            data["employment_info"] = employment_info
        
        if metadata:
            data["metadata"] = metadata
        
        endpoint = BuckzyConfig.get_endpoint("customer_individual")
        return self.client.post(endpoint, json_data=data)
    
    def create_corporate_customer(
        self,
        company_name: str,
        legal_name: str,
        registration_number: str,
        registration_country: str,
        incorporation_date: Union[str, date],
        business_type: str,
        industry: str,
        email: str,
        phone: str,
        website: Optional[str] = None,
        address: Dict[str, str],
        authorized_representatives: List[Dict[str, Any]],
        beneficial_owners: Optional[List[Dict[str, Any]]] = None,
        business_documents: Optional[List[Dict[str, str]]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a corporate customer
        
        Args:
            company_name: Company trading name
            legal_name: Legal company name
            registration_number: Company registration number
            registration_country: Country of registration (ISO 3166-1 alpha-2)
            incorporation_date: Date of incorporation (YYYY-MM-DD or date object)
            business_type: Type of business (e.g., 'corporation', 'llc', 'partnership')
            industry: Industry classification
            email: Company email address
            phone: Company phone number
            website: Company website (optional)
            address: Company address (same format as individual)
            authorized_representatives: List of authorized representatives, each with:
                - first_name: First name
                - last_name: Last name
                - email: Email address
                - phone: Phone number
                - title: Job title
                - authority_level: Authority level
            beneficial_owners: List of beneficial owners (optional), each with:
                - first_name: First name
                - last_name: Last name
                - nationality: Nationality
                - ownership_percentage: Ownership percentage
                - date_of_birth: Date of birth
            business_documents: List of business documents (optional)
            metadata: Additional metadata
        
        Returns:
            Created corporate customer information
        """
        # Validate required address fields
        required_address_fields = ['street1', 'city', 'state', 'postal_code', 'country']
        for field in required_address_fields:
            if field not in address:
                raise BuckzyValidationError(f"Address field '{field}' is required")
        
        # Validate authorized representatives
        if not authorized_representatives:
            raise BuckzyValidationError("At least one authorized representative is required")
        
        required_rep_fields = ['first_name', 'last_name', 'email', 'phone', 'title']
        for i, rep in enumerate(authorized_representatives):
            for field in required_rep_fields:
                if field not in rep:
                    raise BuckzyValidationError(f"Representative {i}: field '{field}' is required")
        
        data = {
            "customer_type": "corporate",
            "company_info": {
                "company_name": company_name,
                "legal_name": legal_name,
                "registration_number": registration_number,
                "registration_country": registration_country,
                "incorporation_date": self._format_date(incorporation_date),
                "business_type": business_type,
                "industry": industry,
                "email": email,
                "phone": phone,
                "website": website
            },
            "address": address,
            "authorized_representatives": authorized_representatives
        }
        
        if beneficial_owners:
            data["beneficial_owners"] = beneficial_owners
        
        if business_documents:
            data["business_documents"] = business_documents
        
        if metadata:
            data["metadata"] = metadata
        
        endpoint = BuckzyConfig.get_endpoint("customer_corporate")
        return self.client.post(endpoint, json_data=data)
    
    def update_customer(
        self,
        customer_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update customer information
        
        Args:
            customer_id: Customer ID
            updates: Dictionary containing fields to update
        
        Returns:
            Updated customer information
        """
        if not updates:
            raise BuckzyValidationError("Updates dictionary cannot be empty")
        
        endpoint = BuckzyConfig.get_endpoint("customer_by_id", customer_id=customer_id)
        return self.client.put(endpoint, json_data=updates)
    
    def delete_customer(self, customer_id: str) -> Dict[str, Any]:
        """
        Delete a customer (soft delete)
        
        Args:
            customer_id: Customer ID
        
        Returns:
            Deletion confirmation
        """
        endpoint = BuckzyConfig.get_endpoint("customer_by_id", customer_id=customer_id)
        return self.client.delete(endpoint)
    
    def get_customer_documents(self, customer_id: str) -> Dict[str, Any]:
        """
        Get all documents for a customer
        
        Args:
            customer_id: Customer ID
        
        Returns:
            List of customer documents
        """
        endpoint = BuckzyConfig.get_endpoint("customer_documents", customer_id=customer_id)
        return self.client.get(endpoint)
    
    def upload_customer_document(
        self,
        customer_id: str,
        document_type: str,
        file_path: str,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Upload a document for a customer
        
        Args:
            customer_id: Customer ID
            document_type: Type of document
            file_path: Path to the file to upload
            description: Document description
        
        Returns:
            Upload response
        """
        # Use the entity documents API for uploading
        return self.client.entity_documents.upload_document(
            entity_id=customer_id,
            document_type=document_type,
            file_path=file_path,
            description=description
        )
    
    def verify_customer(
        self,
        customer_id: str,
        verification_type: str,
        verification_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Initiate customer verification process
        
        Args:
            customer_id: Customer ID
            verification_type: Type of verification ('identity', 'address', 'business')
            verification_data: Verification data specific to type
        
        Returns:
            Verification initiation response
        """
        data = {
            "verification_type": verification_type,
            "verification_data": verification_data
        }
        
        endpoint = BuckzyConfig.get_endpoint("customer_verification", customer_id=customer_id)
        return self.client.post(endpoint, json_data=data)
    
    def get_verification_status(self, customer_id: str) -> Dict[str, Any]:
        """
        Get customer verification status
        
        Args:
            customer_id: Customer ID
        
        Returns:
            Verification status information
        """
        endpoint = BuckzyConfig.get_endpoint("customer_verification", customer_id=customer_id)
        return self.client.get(endpoint)
    
    def start_onboarding(
        self,
        customer_id: str,
        onboarding_type: str = "standard",
        callback_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Start customer onboarding process
        
        Args:
            customer_id: Customer ID
            onboarding_type: Type of onboarding process
            callback_url: URL to receive onboarding status updates
        
        Returns:
            Onboarding process information
        """
        data = {
            "onboarding_type": onboarding_type
        }
        
        if callback_url:
            data["callback_url"] = callback_url
        
        endpoint = BuckzyConfig.get_endpoint("customer_onboarding", customer_id=customer_id)
        return self.client.post(endpoint, json_data=data)
    
    def get_onboarding_status(self, customer_id: str) -> Dict[str, Any]:
        """
        Get customer onboarding status
        
        Args:
            customer_id: Customer ID
        
        Returns:
            Onboarding status information
        """
        endpoint = BuckzyConfig.get_endpoint("customer_onboarding", customer_id=customer_id)
        return self.client.get(endpoint)
    
    def search_customers(
        self,
        query: str,
        customer_type: Optional[str] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Search customers by name, email, or other identifiers
        
        Args:
            query: Search query
            customer_type: Filter by customer type
            limit: Maximum number of results
        
        Returns:
            Search results
        """
        params = {
            "q": query,
            "limit": min(limit, 100)
        }
        
        if customer_type:
            params["customer_type"] = customer_type
        
        endpoint = BuckzyConfig.get_endpoint("customers")
        return self.client.get(endpoint, params=params)
    
    def update_customer_status(
        self,
        customer_id: str,
        status: str,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update customer status
        
        Args:
            customer_id: Customer ID
            status: New status ('active', 'inactive', 'suspended', 'blocked')
            reason: Reason for status change
        
        Returns:
            Status update confirmation
        """
        if status not in ['active', 'inactive', 'suspended', 'blocked']:
            raise BuckzyValidationError("Status must be one of: active, inactive, suspended, blocked")
        
        data = {"status": status}
        if reason:
            data["reason"] = reason
        
        endpoint = BuckzyConfig.get_endpoint("customer_by_id", customer_id=customer_id)
        return self.client.patch(endpoint, json_data=data)
    
    def get_customer_risk_profile(self, customer_id: str) -> Dict[str, Any]:
        """
        Get customer risk assessment profile
        
        Args:
            customer_id: Customer ID
        
        Returns:
            Risk profile information
        """
        endpoint = BuckzyConfig.get_endpoint("customer_by_id", customer_id=customer_id) + "/risk-profile"
        return self.client.get(endpoint)
    
    def _format_date(self, date_value: Union[str, datetime, date]) -> str:
        """
        Format date to ISO string format (YYYY-MM-DD)
        
        Args:
            date_value: Date in various formats
        
        Returns:
            Formatted date string
        """
        if isinstance(date_value, str):
            return date_value
        elif isinstance(date_value, datetime):
            return date_value.strftime("%Y-%m-%d")
        elif isinstance(date_value, date):
            return date_value.strftime("%Y-%m-%d")
        else:
            raise BuckzyValidationError("Date must be a string, datetime, or date object") 