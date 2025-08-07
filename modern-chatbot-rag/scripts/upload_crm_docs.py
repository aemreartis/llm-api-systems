#!/usr/bin/env python3
"""
Script to upload CRM documents to the RAG system
"""

import requests
import os
import sys
import json
from pathlib import Path

# API configuration
API_BASE_URL = "http://localhost:8000"
CRM_DOCS_PATH = "../../crm_docs"

def read_document(file_path):
    """Read document content from file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return None

def upload_document(doc_id, title, content, source="crm_docs"):
    """Upload a single document to the RAG system"""
    try:
        payload = [{
            "id": doc_id,
            "title": title,
            "content": content,
            "source": source,
            "namespace": "default"
        }]
        
        response = requests.post(
            f"{API_BASE_URL}/upload-documents",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Successfully uploaded: {title}")
            print(f"   Indexed count: {result.get('indexed_count', 0)}")
            return True
        else:
            print(f"❌ Failed to upload {title}: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error uploading {title}: {e}")
        return False

def main():
    """Main function to upload all CRM documents"""
    print("🚀 Starting CRM documents upload to RAG system...")
    
    # Check if API is accessible
    try:
        health_response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        if health_response.status_code != 200:
            print("❌ API is not accessible. Make sure the backend server is running on http://localhost:8000")
            sys.exit(1)
        print("✅ API is healthy and accessible")
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        print("Make sure the backend server is running on http://localhost:8000")
        sys.exit(1)
    
    # Get the script directory and navigate to CRM docs
    script_dir = Path(__file__).parent
    crm_docs_dir = script_dir / CRM_DOCS_PATH
    
    if not crm_docs_dir.exists():
        print(f"❌ CRM docs directory not found: {crm_docs_dir}")
        sys.exit(1)
    
    print(f"📁 Looking for documents in: {crm_docs_dir.absolute()}")
    
    # Find and upload all text files
    uploaded_count = 0
    total_files = 0
    
    # Supported file extensions
    supported_extensions = ['.txt', '.md', '.rst']
    
    for file_path in crm_docs_dir.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            total_files += 1
            print(f"\n📄 Processing: {file_path.name}")
            
            # Read document content
            content = read_document(file_path)
            if content is None:
                continue
            
            # Generate document ID and title
            doc_id = f"crm_{file_path.stem}"
            title = f"CRM Help: {file_path.stem.replace('_', ' ').title()}"
            
            # Upload document
            if upload_document(doc_id, title, content):
                uploaded_count += 1
    
    # Summary
    print(f"\n📊 Upload Summary:")
    print(f"   Total files found: {total_files}")
    print(f"   Successfully uploaded: {uploaded_count}")
    print(f"   Failed uploads: {total_files - uploaded_count}")
    
    if uploaded_count > 0:
        print(f"\n🎉 Documents are now available in your RAG chatbot!")
        print(f"   Try asking: 'Yeni müşteri nasıl eklerim?' or 'How do I add a new customer?'")
    else:
        print(f"\n⚠️  No documents were uploaded successfully.")

if __name__ == "__main__":
    main() 