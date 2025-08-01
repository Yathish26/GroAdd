import json
import requests
import time
import os
from typing import List, Dict, Any

class DocumentUploader:
    def __init__(self, server_url: str, admin_token: str, json_file_path: str):
        """
        Initialize the document uploader
        
        Args:
            server_url: The server endpoint URL where documents will be posted
            admin_token: The admin token for authentication
            json_file_path: Path to the JSON file containing documents
        """
        self.server_url = server_url
        self.admin_token = admin_token
        self.json_file_path = json_file_path
        self.session = requests.Session()
        
        # Set up cookies with admin_token
        self.session.cookies.update({'admin_token': admin_token})
        
        # Set up headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'Document Uploader Script'
        })
    
    def load_documents(self) -> List[Dict[Any, Any]]:
        """
        Load documents from JSON file
        
        Returns:
            List of document dictionaries
        """
        try:
            with open(self.json_file_path, 'r', encoding='utf-8') as file:
                documents = json.load(file)
                print(f"✅ Successfully loaded {len(documents)} documents from {self.json_file_path}")
                return documents
        except FileNotFoundError:
            print(f"❌ Error: File {self.json_file_path} not found")
            return []
        except json.JSONDecodeError as e:
            print(f"❌ Error: Invalid JSON format in {self.json_file_path}: {e}")
            return []
        except Exception as e:
            print(f"❌ Error loading documents: {e}")
            return []
    
    def upload_document(self, document: Dict[Any, Any], index: int) -> bool:
        """
        Upload a single document to the server
        
        Args:
            document: Document dictionary to upload
            index: Index of the document (for logging)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"📤 Uploading document {index + 1}: {document.get('name', 'Unknown')}")
            
            response = self.session.post(
                self.server_url,
                json=document,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                print(f"✅ Successfully uploaded: {document.get('name', 'Unknown')} (Status: {response.status_code})")
                return True
            else:
                print(f"❌ Failed to upload {document.get('name', 'Unknown')}: Status {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            print(f"⏰ Timeout uploading {document.get('name', 'Unknown')}")
            return False
        except requests.exceptions.ConnectionError:
            print(f"🔌 Connection error uploading {document.get('name', 'Unknown')}")
            return False
        except Exception as e:
            print(f"❌ Error uploading {document.get('name', 'Unknown')}: {e}")
            return False
    
    def upload_all_documents(self, delay_seconds: float = 1.0) -> Dict[str, int]:
        """
        Upload all documents from the JSON file
        
        Args:
            delay_seconds: Delay between uploads (to avoid overwhelming the server)
            
        Returns:
            Dictionary with upload statistics
        """
        documents = self.load_documents()
        if not documents:
            return {'total': 0, 'successful': 0, 'failed': 0}
        
        successful_uploads = 0
        failed_uploads = 0
        
        print(f"🚀 Starting upload of {len(documents)} documents...")
        print(f"📍 Server URL: {self.server_url}")
        print(f"⏱️  Delay between uploads: {delay_seconds} seconds")
        print("-" * 50)
        
        for index, document in enumerate(documents):
            if self.upload_document(document, index):
                successful_uploads += 1
            else:
                failed_uploads += 1
            
            # Add delay between uploads (except for the last one)
            if index < len(documents) - 1:
                print(f"⏳ Waiting {delay_seconds} seconds before next upload...")
                time.sleep(delay_seconds)
        
        # Print summary
        print("-" * 50)
        print(f"📊 Upload Summary:")
        print(f"   Total documents: {len(documents)}")
        print(f"   Successful: {successful_uploads}")
        print(f"   Failed: {failed_uploads}")
        print(f"   Success rate: {(successful_uploads/len(documents)*100):.1f}%")
        
        return {
            'total': len(documents),
            'successful': successful_uploads,
            'failed': failed_uploads
        }

def main():
    """
    Main function to configure and run the document uploader
    """
    # Configuration - Update these values according to your setup
    SERVER_URL = "http://192.168.1.35:5000/admin/products"  # Replace with your actual endpoint
    ADMIN_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhZG1pbiI6dHJ1ZSwiaWF0IjoxNzUzNTEyNDk3LCJleHAiOjE3NTM1OTg4OTd9.O9PTNIALcSppVFuFDo0VObdDmeCYG9d3BGIHLiMY9YE"  # Replace with your actual admin token
    JSON_FILE_PATH = "products.json"  # Path to your JSON file
    DELAY_BETWEEN_UPLOADS = 0.2  # Delay in seconds between uploads
    
    # Check if JSON file exists
    if not os.path.exists(JSON_FILE_PATH):
        print(f"❌ Error: JSON file '{JSON_FILE_PATH}' not found in current directory")
        print("Please make sure the JSON file exists and the path is correct.")
        return
    
    # Create uploader instance
    uploader = DocumentUploader(
        server_url=SERVER_URL,
        admin_token=ADMIN_TOKEN,
        json_file_path=JSON_FILE_PATH
    )
    
    # Upload all documents
    try:
        results = uploader.upload_all_documents(delay_seconds=DELAY_BETWEEN_UPLOADS)
        
        if results['failed'] == 0:
            print("🎉 All documents uploaded successfully!")
        elif results['successful'] > 0:
            print("⚠️  Some documents failed to upload. Check the logs above for details.")
        else:
            print("💥 All uploads failed. Please check your server URL and admin token.")
            
    except KeyboardInterrupt:
        print("\n🛑 Upload process interrupted by user")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")

if __name__ == "__main__":
    main()
