import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Optional
import random

class QuotesDatabase:
    """Database handler untuk quotes - Optimized for 10K quotes"""
    
    def __init__(self, csv_path: str = 'data/quotes.csv'):
        self.csv_path = csv_path
        self.quotes: List[Dict] = []
        self.metadata: Dict = {}
        self.author_index: Dict[str, List[Dict]] = {}
        self._load_quotes()
    
    def _load_quotes(self) -> bool:
        """Load quotes dari CSV file"""
        if not os.path.exists(self. csv_path):
            print(f"❌ Error: {self.csv_path} not found!")
            print(f"💡 Please download a quotes dataset from Kaggle")
            print(f"   and save it as:  {self.csv_path}")
            return False
        
        print(f"📖 Loading quotes from {self.csv_path}...")
        
        try:
            # Read CSV with pandas
            df = pd.read_csv(self.csv_path)
            
            print(f"📋 Columns found: {list(df.columns)}")
            print(f"📊 Total rows in CSV: {len(df):,}")
            
            # Detect column names (different datasets have different column names)
            quote_col = self._detect_column(df, ['quote', 'text', 'quotes', 'content'])
            author_col = self._detect_column(df, ['author', 'authors', 'by'])
            category_col = self._detect_column(df, ['category', 'categories', 'tags', 'genre'])
            
            if not quote_col or not author_col: 
                print("❌ Could not find quote or author columns!")
                print(f"   Available columns: {list(df.columns)}")
                return False
            
            print(f"✅ Using columns: quote='{quote_col}', author='{author_col}'")
            
            # Clean data
            df = df.dropna(subset=[quote_col, author_col])
            df[quote_col] = df[quote_col].astype(str).str.strip()
            df[author_col] = df[author_col].astype(str).str.strip()
            
            # Remove empty quotes
            df = df[df[quote_col].str.len() > 10]
            
            # Remove duplicates
            original_count = len(df)
            df = df.drop_duplicates(subset=[quote_col])
            duplicates_removed = original_count - len(df)
            if duplicates_removed > 0:
                print(f"🗑️  Removed {duplicates_removed: ,} duplicate quotes")
            
            # ✅ Limit to 10,000 quotes for optimal performance
            MAX_QUOTES = 10000
            if len(df) > MAX_QUOTES:
                print(f"⚡ Limiting to {MAX_QUOTES: ,} quotes for optimal performance")
                df = df. head(MAX_QUOTES)
            else:
                print(f"📚 Loading all {len(df):,} quotes")
            
            # Convert to list of dictionaries
            self.quotes = []
            for i, row in df.iterrows():
                quote_data = {
                    'id': len(self.quotes) + 1,
                    'quote': row[quote_col],
                    'text': row[quote_col],  # Alias
                    'author': row[author_col]
                }
                
                # Add category if exists
                if category_col and pd.notna(row. get(category_col)):
                    category_value = str(row[category_col])
                    quote_data['category'] = category_value
                    # Split tags if they contain separators
                    if '|' in category_value or ',' in category_value:
                        tags = category_value.replace('|', ',').split(',')
                        quote_data['tags'] = [t.strip() for t in tags]
                
                self.quotes. append(quote_data)
            
            # Build author index for faster search
            self._build_author_index()
            
            # Generate metadata
            authors = df[author_col].nunique()
            self.metadata = {
                'total': len(self.quotes),
                'totalAuthors': int(authors),
                'source':  'Kaggle Dataset',
                'lastUpdated': datetime. now().isoformat(),
                'version': '1.0.0'
            }
            
            print(f"✅ Successfully loaded {len(self.quotes):,} quotes")
            print(f"📊 Total unique authors: {authors: ,}")
            print(f"💾 Estimated memory usage: ~{len(self.quotes) * 0.0015:.1f} MB")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading quotes:  {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _detect_column(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[str]:
        """Detect column name from list of possibilities"""
        columns_lower = [c.lower() for c in df.columns]
        for name in possible_names:
            if name. lower() in columns_lower:
                # Return original column name (with correct case)
                idx = columns_lower.index(name.lower())
                return df.columns[idx]
        return None
    
    def _build_author_index(self):
        """Build index for faster author search"""
        self.author_index = {}
        for quote in self.quotes:
            author_lower = quote['author'].lower()
            if author_lower not in self.author_index:
                self.author_index[author_lower] = []
            self. author_index[author_lower]. append(quote)
        
        print(f"🔍 Built author index for {len(self.author_index):,} unique authors")
    
    def get_all(self, page: int = 1, per_page: int = 50) -> Dict:
        """Get all quotes with pagination"""
        per_page = min(per_page, 100)  # Max 100 per page
        start = (page - 1) * per_page
        end = start + per_page
        
        total_pages = (len(self.quotes) + per_page - 1) // per_page
        
        return {
            'page': page,
            'per_page': per_page,
            'total':  len(self.quotes),
            'total_pages': total_pages,
            'quotes': self. quotes[start:end]
        }
    
    def get_by_id(self, quote_id: int) -> Optional[Dict]:
        """Get quote by ID"""
        return next((q for q in self.quotes if q['id'] == quote_id), None)
    
    def get_random(self, count: int = 1) -> List[Dict]:
        """Get random quote(s)"""
        count = min(count, len(self.quotes), 100)
        if count == 0 or not self.quotes:
            return []
        return random.sample(self.quotes, count)
    
    def search_by_author(self, author_name:  str) -> List[Dict]:
        """Search quotes by author name (optimized with index)"""
        author_lower = author_name.lower()
        
        # Try exact match first
        if author_lower in self. author_index:
            return self.author_index[author_lower]
        
        # Fallback to partial match
        results = []
        for author, quotes in self.author_index.items():
            if author_lower in author: 
                results.extend(quotes)
        
        return results
    
    def search_by_text(self, keyword: str) -> List[Dict]:
        """Search quotes by keyword in text or author"""
        keyword_lower = keyword.lower()
        return [
            q for q in self.quotes 
            if keyword_lower in q['quote'].lower() or 
               keyword_lower in q['author']. lower()
        ]
    
    def get_all_authors(self) -> List[str]:
        """Get list of all unique authors"""
        authors = sorted(list(self.author_index.keys()))
        return [a. title() for a in authors]  # Title case for better display
    
    def get_metadata(self) -> Dict:
        """Get database metadata"""
        return self.metadata

# Global database instance
db = QuotesDatabase()