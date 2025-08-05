"""
Entity Documents Management API endpoints
"""

import os
import mimetypes
from typing import Dict, Any, List, Optional, Union, BinaryIO
from ..config import BuckzyConfig
from ..exceptions import BuckzyValidationError


class EntityDocumentsAPI:
    """API for managing entity documents"""
    
    def __init__(self, client):
        """
        Initialize Entity Documents API
        
        Args:
            client: BuckzyClient instance
        """
        self.client = client
    
    def list_documents(
        self, 
        entity_id: Optional[str] = None,
        document_type: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List entity documents
        
        Args:
            entity_id: Filter by entity ID
            document_type: Filter by document type (e.g., 'passport', 'license', 'certificate')
            status: Filter by status ('pending', 'approved', 'rejected')
            limit: Number of documents to return (max 100)
            offset: Number of documents to skip
        
        Returns:
            List of documents with metadata
        """
        params = {
            "limit": min(limit, 100),
            "offset": offset
        }
        
        if entity_id:
            params["entity_id"] = entity_id
        if document_type:
            params["document_type"] = document_type
        if status:
            params["status"] = status
        
        endpoint = BuckzyConfig.get_endpoint("entity_documents")
        return self.client.get(endpoint, params=params)
    
    def get_document(self, document_id: str) -> Dict[str, Any]:
        """
        Get document details by ID
        
        Args:
            document_id: Document ID
        
        Returns:
            Document details
        """
        endpoint = BuckzyConfig.get_endpoint("entity_document_status", document_id=document_id)
        return self.client.get(endpoint)
    
    def upload_document(
        self,
        entity_id: str,
        document_type: str,
        file_path: Optional[str] = None,
        file_content: Optional[bytes] = None,
        file_name: Optional[str] = None,
        file_obj: Optional[BinaryIO] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Upload a document for an entity
        
        Args:
            entity_id: Entity ID
            document_type: Type of document (e.g., 'passport', 'license', 'certificate')
            file_path: Path to file to upload
            file_content: File content as bytes
            file_name: Name of the file
            file_obj: File-like object
            description: Document description
            metadata: Additional document metadata
        
        Returns:
            Upload response with document ID
        """
        # Validate inputs
        if not any([file_path, file_content, file_obj]):
            raise BuckzyValidationError("One of file_path, file_content, or file_obj must be provided")
        
        # Prepare file data
        if file_path:
            if not os.path.exists(file_path):
                raise BuckzyValidationError(f"File not found: {file_path}")
            
            file_size = os.path.getsize(file_path)
            if file_size > BuckzyConfig.MAX_FILE_SIZE:
                raise BuckzyValidationError(f"File size ({file_size} bytes) exceeds maximum allowed size ({BuckzyConfig.MAX_FILE_SIZE} bytes)")
            
            content_type, _ = mimetypes.guess_type(file_path)
            if content_type not in BuckzyConfig.SUPPORTED_FILE_TYPES:
                raise BuckzyValidationError(f"Unsupported file type: {content_type}")
            
            file_name = file_name or os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                file_content = f.read()
        
        elif file_obj:
            file_content = file_obj.read()
            file_name = file_name or getattr(file_obj, 'name', 'document')
        
        if not file_name:
            raise BuckzyValidationError("file_name must be provided when using file_content")
        
        # Prepare request data
        data = {
            "entity_id": entity_id,
            "document_type": document_type
        }
        
        if description:
            data["description"] = description
        
        if metadata:
            data["metadata"] = metadata
        
        # Prepare files for upload
        files = {
            "file": (file_name, file_content)
        }
        
        endpoint = BuckzyConfig.get_endpoint("entity_document_upload")
        return self.client.post(endpoint, data=data, files=files)
    
    def update_document(
        self,
        document_id: str,
        status: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Update document information
        
        Args:
            document_id: Document ID
            status: New document status
            description: Updated description
            metadata: Updated metadata
        
        Returns:
            Updated document information
        """
        data = {}
        
        if status:
            data["status"] = status
        if description:
            data["description"] = description
        if metadata:
            data["metadata"] = metadata
        
        if not data:
            raise BuckzyValidationError("At least one field must be provided for update")
        
        endpoint = BuckzyConfig.get_endpoint("entity_document_status", document_id=document_id)
        return self.client.put(endpoint, json_data=data)
    
    def download_document(self, document_id: str) -> bytes:
        """
        Download document content
        
        Args:
            document_id: Document ID
        
        Returns:
            Document content as bytes
        """
        endpoint = BuckzyConfig.get_endpoint("entity_document_download", document_id=document_id)
        response = self.client._make_request("GET", endpoint)
        return response.content
    
    def delete_document(self, document_id: str) -> Dict[str, Any]:
        """
        Delete a document
        
        Args:
            document_id: Document ID
        
        Returns:
            Deletion confirmation
        """
        endpoint = BuckzyConfig.get_endpoint("entity_document_status", document_id=document_id)
        return self.client.delete(endpoint)
    
    def get_document_status(self, document_id: str) -> Dict[str, Any]:
        """
        Get document processing status
        
        Args:
            document_id: Document ID
        
        Returns:
            Document status information
        """
        endpoint = BuckzyConfig.get_endpoint("entity_document_status", document_id=document_id)
        return self.client.get(endpoint)
    
    def search_documents(
        self,
        query: str,
        entity_id: Optional[str] = None,
        document_type: Optional[str] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Search documents by content or metadata
        
        Args:
            query: Search query
            entity_id: Filter by entity ID
            document_type: Filter by document type
            limit: Maximum number of results
        
        Returns:
            Search results
        """
        params = {
            "q": query,
            "limit": min(limit, 100)
        }
        
        if entity_id:
            params["entity_id"] = entity_id
        if document_type:
            params["document_type"] = document_type
        
        endpoint = BuckzyConfig.get_endpoint("entity_documents")
        return self.client.get(endpoint, params=params)
    
    def bulk_upload_documents(
        self,
        documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Upload multiple documents in a single request
        
        Args:
            documents: List of document dictionaries, each containing:
                - entity_id: str
                - document_type: str
                - file_path: str or file_content: bytes
                - file_name: str (optional)
                - description: str (optional)
                - metadata: dict (optional)
        
        Returns:
            Bulk upload results
        """
        if not documents:
            raise BuckzyValidationError("At least one document must be provided")
        
        if len(documents) > 10:  # Limit bulk uploads
            raise BuckzyValidationError("Maximum 10 documents allowed per bulk upload")
        
        # Prepare bulk upload data
        files = {}
        data = {"documents": []}
        
        for i, doc in enumerate(documents):
            if "entity_id" not in doc or "document_type" not in doc:
                raise BuckzyValidationError(f"Document {i}: entity_id and document_type are required")
            
            # Handle file content
            if "file_path" in doc:
                file_path = doc["file_path"]
                if not os.path.exists(file_path):
                    raise BuckzyValidationError(f"Document {i}: File not found: {file_path}")
                
                file_name = doc.get("file_name", os.path.basename(file_path))
                with open(file_path, 'rb') as f:
                    file_content = f.read()
            elif "file_content" in doc:
                file_content = doc["file_content"]
                file_name = doc.get("file_name", f"document_{i}")
            else:
                raise BuckzyValidationError(f"Document {i}: file_path or file_content must be provided")
            
            files[f"file_{i}"] = (file_name, file_content)
            
            # Prepare document metadata
            doc_data = {
                "entity_id": doc["entity_id"],
                "document_type": doc["document_type"],
                "file_index": i
            }
            
            if "description" in doc:
                doc_data["description"] = doc["description"]
            if "metadata" in doc:
                doc_data["metadata"] = doc["metadata"]
            
            data["documents"].append(doc_data)
        
        endpoint = BuckzyConfig.get_endpoint("entity_document_upload")
        return self.client.post(endpoint, data=data, files=files) 