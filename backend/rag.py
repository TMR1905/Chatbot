import os
import re
from typing import List, Dict

# Store documents in memory
documents = []


def load_documents():
    """Load all documents from knowledge_base folder"""
    global documents
    
    knowledge_path = "./knowledge_base"
    
    if documents:
        print("Documents already loaded")
        return
    
    for filename in os.listdir(knowledge_path):
        if filename.endswith(".txt"):
            filepath = os.path.join(knowledge_path, filename)
            
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
            
            # Split into chunks with overlap
            chunks = split_into_chunks(content)
            
            for chunk in chunks:
                documents.append({
                    "source": filename,
                    "content": chunk
                })
    
    print(f"Loaded {len(documents)} chunks from knowledge base")


def split_into_chunks(text, chunk_size=500, overlap=100):
    """Split text into smaller pieces with overlap"""
    
    chunks = []
    full_text = text.strip()
    
    if len(full_text) <= chunk_size:
        return [full_text]
    
    start = 0
    
    while start < len(full_text):
        end = start + chunk_size
        
        if end < len(full_text):
            # Try to end at a sentence
            sentence_end = full_text.rfind(". ", start, end)
            if sentence_end > start + chunk_size // 2:
                end = sentence_end + 1
        
        chunk = full_text[start:end].strip()
        
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
        
        if end >= len(full_text):
            break
    
    return chunks


def search_knowledge(query: str, n_results: int = 3) -> List[Dict]:
    """Search knowledge base using keyword matching"""
    
    # Make sure documents are loaded
    if not documents:
        load_documents()
    
    # Clean and split query into keywords
    query_lower = query.lower()
    keywords = re.findall(r'\b\w+\b', query_lower)
    
    # Remove common words that don't help searching
    stop_words = {'a', 'an', 'the', 'is', 'are', 'was', 'were', 'do', 'does', 
                  'did', 'have', 'has', 'had', 'be', 'been', 'being', 'i', 
                  'you', 'we', 'they', 'what', 'how', 'when', 'where', 'why',
                  'can', 'could', 'would', 'should', 'my', 'your', 'to', 'for'}
    
    keywords = [w for w in keywords if w not in stop_words and len(w) > 2]
    
    # Score each document
    scored_docs = []
    
    for doc in documents:
        content_lower = doc["content"].lower()
        score = 0
        
        for keyword in keywords:
            # Count how many times keyword appears
            count = content_lower.count(keyword)
            score += count
            
            # Bonus for exact phrase match
            if keyword in content_lower:
                score += 2
        
        if score > 0:
            scored_docs.append({
                "source": doc["source"],
                "content": doc["content"],
                "score": score
            })
    
    # Sort by score (highest first)
    scored_docs.sort(key=lambda x: x["score"], reverse=True)
    
    # Return top results without score
    results = []
    for doc in scored_docs[:n_results]:
        results.append({
            "source": doc["source"],
            "content": doc["content"]
        })
    
    return results


# Load documents when this file is imported
load_documents()