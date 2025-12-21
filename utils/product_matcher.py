"""Product matching and similarity detection utilities."""

from typing import List, Dict
import re


class ProductMatcher:
    """Match and compare products based on their attributes."""
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Normalize text for comparison.
        
        Args:
            text: The text to normalize
            
        Returns:
            Normalized text
        """
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep alphanumeric and spaces
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    @staticmethod
    def extract_key_terms(product_name: str) -> List[str]:
        """
        Extract key terms from product name.
        
        Args:
            product_name: The product name
            
        Returns:
            List of key terms
        """
        normalized = ProductMatcher.normalize_text(product_name)
        
        # Common stop words to remove
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can'
        }
        
        words = normalized.split()
        key_terms = [word for word in words if word not in stop_words and len(word) > 2]
        
        return key_terms
    
    @staticmethod
    def calculate_similarity(name1: str, name2: str) -> float:
        """
        Calculate similarity between two product names.
        
        Args:
            name1: First product name
            name2: Second product name
            
        Returns:
            Similarity score between 0 and 1
        """
        terms1 = set(ProductMatcher.extract_key_terms(name1))
        terms2 = set(ProductMatcher.extract_key_terms(name2))
        
        if not terms1 or not terms2:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(terms1.intersection(terms2))
        union = len(terms1.union(terms2))
        
        return intersection / union if union > 0 else 0.0
    
    @staticmethod
    def is_similar_product(reference_name: str, candidate_name: str, threshold: float = 0.3) -> bool:
        """
        Check if two products are similar.
        
        Args:
            reference_name: Reference product name
            candidate_name: Candidate product name
            threshold: Similarity threshold (0-1)
            
        Returns:
            True if similar, False otherwise
        """
        similarity = ProductMatcher.calculate_similarity(reference_name, candidate_name)
        return similarity >= threshold
    
    @staticmethod
    def create_search_query(product_name: str, max_terms: int = 5) -> str:
        """
        Create a search query from product name.
        
        Args:
            product_name: The product name
            max_terms: Maximum number of terms to include
            
        Returns:
            Search query string
        """
        key_terms = ProductMatcher.extract_key_terms(product_name)
        
        # Take most important terms (first few terms are usually most relevant)
        selected_terms = key_terms[:max_terms]
        
        return ' '.join(selected_terms)
