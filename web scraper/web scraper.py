import tkinter as tk
from tkinter import messagebox, filedialog, ttk, scrolledtext
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime
import threading
import json
import os
import re
from collections import Counter
from typing import Dict, List, Tuple
import csv


# ==================== COLOR SCHEME ====================
class Colors:
    """Professional Healthcare Color Palette"""
    PRIMARY = "#1976D2"          # Medical Blue
    PRIMARY_DARK = "#0D47A1"     # Dark Blue
    PRIMARY_LIGHT = "#42A5F5"    # Light Blue
    SECONDARY = "#FFFFFF"        # White
    ACCENT = "#26A69A"           # Teal
    ACCENT_DARK = "#00796B"      # Dark Teal
    BACKGROUND = "#F5F5F5"       # Light Gray
    SURFACE = "#FFFFFF"          # White
    TEXT_PRIMARY = "#212121"     # Dark Gray
    TEXT_SECONDARY = "#757575"   # Medium Gray
    BORDER = "#E0E0E0"           # Light Border
    SUCCESS = "#4CAF50"          # Green
    ERROR = "#F44336"            # Red
    WARNING = "#FF9800"          # Orange
    LIGHT_BG = "#F5F5F5"
    DARK_BG = "#121212"
    DARK_SURFACE = "#1E1E1E"
    DARK_TEXT = "#FFFFFF"


# ==================== HEALTHCARE KEYWORDS ====================
class HealthcareKeywords:
    """Medical and Healthcare terminology for content analysis"""
    
    MEDICAL_TERMS = {
        'disease', 'treatment', 'patient', 'doctor', 'hospital', 'clinical',
        'diagnosis', 'medication', 'therapy', 'surgery', 'cancer', 'diabetes',
        'cardiovascular', 'health', 'medical', 'healthcare', 'pharmaceutical',
        'research', 'study', 'clinical trial', 'vaccine', 'drug', 'fda',
        'who', 'cdc', 'biomedical', 'infectious', 'chronic', 'acute',
        'symptoms', 'syndrome', 'disorder', 'condition', 'pathology',
        'epidemiology', 'virus', 'bacteria', 'immune', 'antibody',
        'enzyme', 'protein', 'gene', 'genetic', 'genome', 'mutation',
        'covid', 'coronavirus', 'infection', 'inflammation', 'wound',
        'rehabilitation', 'nursing', 'psychiatry', 'neurology', 'cardiology',
        'oncology', 'pediatrics', 'geriatrics', 'psychiatrist', 'surgeon',
        'diagnosis', 'prognosis', 'treatment plan', 'prescription'
    }
    
    RESEARCH_INDICATORS = {
        'research', 'study', 'analysis', 'findings', 'results', 'methodology',
        'abstract', 'conclusion', 'evidence', 'clinical trial', 'published',
        'peer-reviewed', 'journal', 'scientific', 'experiment', 'hypothesis'
    }
    
    ORGANIZATIONS = {
        'who', 'cdc', 'fda', 'nih', 'nhs', 'who.int', 'cdc.gov', 'fda.gov',
        'world health organization', 'centers for disease control',
        'food and drug administration'
    }


# ==================== WEB SCRAPER ENGINE ====================
class WebScraperEngine:
    """Core web scraping functionality"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        self.timeout = 15
    
    def validate_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def fetch_webpage(self, url: str) -> Tuple[BeautifulSoup, str]:
        """Fetch and parse webpage"""
        if not self.validate_url(url):
            raise ValueError("Invalid URL format")
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        response = requests.get(url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        return BeautifulSoup(response.text, 'html.parser'), url
    
    def extract_page_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title = soup.find('title')
        return title.string if title else "Not found"
    
    def extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta = soup.find('meta', attrs={'name': 'description'})
        return meta.get('content', 'Not found') if meta else "Not found"
    
    def extract_headings(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all heading levels"""
        headings = {'H1': [], 'H2': [], 'H3': []}
        
        for h1 in soup.find_all('h1'):
            text = h1.get_text(strip=True)
            if text:
                headings['H1'].append(text)
        
        for h2 in soup.find_all('h2'):
            text = h2.get_text(strip=True)
            if text:
                headings['H2'].append(text)
        
        for h3 in soup.find_all('h3'):
            text = h3.get_text(strip=True)
            if text:
                headings['H3'].append(text)
        
        return headings
    
    def extract_paragraphs(self, soup: BeautifulSoup) -> List[str]:
        """Extract paragraph text"""
        paragraphs = []
        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if text and len(text) > 20:
                paragraphs.append(text)
        return paragraphs
    
    def extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract all links with text and URLs"""
        links = []
        seen = set()
        
        for a in soup.find_all('a', href=True):
            href = a.get('href', '')
            text = a.get_text(strip=True)
            
            if href and text:
                full_url = urljoin(base_url, href)
                if full_url not in seen:
                    links.append({'text': text, 'url': full_url})
                    seen.add(full_url)
        
        return links
    
    def extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract all images"""
        images = []
        
        for img in soup.find_all('img'):
            src = img.get('src', '')
            alt = img.get('alt', 'No description')
            
            if src:
                full_url = urljoin(base_url, src)
                images.append({'alt': alt, 'src': full_url})
        
        return images
    
    def extract_author(self, soup: BeautifulSoup) -> str:
        """Extract author information"""
        author_patterns = [
            soup.find('meta', attrs={'name': 'author'}),
            soup.find('span', class_=re.compile('author', re.I)),
            soup.find('div', class_=re.compile('author', re.I))
        ]
        
        for pattern in author_patterns:
            if pattern:
                return pattern.get_text(strip=True)[:100]
        
        return "Not found"
    
    def extract_publication_date(self, soup: BeautifulSoup) -> str:
        """Extract publication date"""
        date_patterns = [
            soup.find('meta', attrs={'property': 'article:published_time'}),
            soup.find('meta', attrs={'name': 'publish_date'}),
            soup.find('time')
        ]
        
        for pattern in date_patterns:
            if pattern:
                return pattern.get('content', pattern.get_text(strip=True))[:50]
        
        return "Not found"


# ==================== CONTENT ANALYZER ====================
class ContentAnalyzer:
    """Advanced content analysis and statistics"""
    
    @staticmethod
    def analyze_content(content: Dict) -> Dict:
        """Generate comprehensive content analysis"""
        analysis = {}
        
        # Word count
        all_text = " ".join(content.get('paragraphs', []))
        words = all_text.split()
        analysis['total_words'] = len(words)
        analysis['unique_words'] = len(set(words))
        
        # Content statistics
        analysis['heading_count'] = (
            len(content.get('headings', {}).get('H1', [])) +
            len(content.get('headings', {}).get('H2', [])) +
            len(content.get('headings', {}).get('H3', []))
        )
        analysis['paragraph_count'] = len(content.get('paragraphs', []))
        analysis['link_count'] = len(content.get('links', []))
        analysis['image_count'] = len(content.get('images', []))
        
        # Average metrics
        analysis['avg_paragraph_length'] = (
            round(len(words) / max(analysis['paragraph_count'], 1), 2)
        )
        
        # Keyword frequency
        filtered_words = [w.lower() for w in words if len(w) > 3]
        analysis['keyword_frequency'] = Counter(filtered_words).most_common(15)
        
        return analysis
    
    @staticmethod
    def detect_healthcare_content(content: Dict) -> Dict:
        """Analyze healthcare-specific content"""
        all_text = " ".join(content.get('paragraphs', []))
        all_text_lower = all_text.lower()
        
        healthcare_score = 0
        detected_terms = []
        
        # Check for medical terms
        for term in HealthcareKeywords.MEDICAL_TERMS:
            count = all_text_lower.count(term)
            if count > 0:
                healthcare_score += min(count, 5)
                detected_terms.append((term, count))
        
        # Check for research indicators
        research_score = 0
        for term in HealthcareKeywords.RESEARCH_INDICATORS:
            if term in all_text_lower:
                research_score += 2
        
        # Check for organizations
        org_found = []
        for org in HealthcareKeywords.ORGANIZATIONS:
            if org in all_text_lower:
                org_found.append(org)
        
        return {
            'healthcare_score': min(healthcare_score, 100),
            'is_research': research_score >= 10,
            'detected_terms': sorted(detected_terms, key=lambda x: x[1], reverse=True)[:10],
            'organizations': org_found,
            'classification': ContentAnalyzer._classify_content(healthcare_score, research_score)
        }
    
    @staticmethod
    def _classify_content(health_score: int, research_score: int) -> str:
        """Classify content type"""
        if health_score >= 50 and research_score >= 10:
            return "Medical Research Article"
        elif health_score >= 50:
            return "Healthcare Content"
        elif research_score >= 10:
            return "Research Article"
        else:
            return "General Content"


# ==================== REPORT GENERATOR ====================
class ReportGenerator:
    """Generate and export reports in multiple formats"""
    
    @staticmethod
    def generate_text_report(url: str, content: Dict, analysis: Dict, 
                           healthcare_analysis: Dict) -> str:
        """Generate formatted text report"""
        report = []
        
        # Header
        report.append("=" * 80)
        report.append("HEALTHCARE RESEARCH WEB SCRAPER PRO - REPORT")
        report.append("=" * 80)
        report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"URL: {url}")
        report.append(f"Classification: {healthcare_analysis['classification']}")
        report.append(f"Healthcare Score: {healthcare_analysis['healthcare_score']}/100")
        
        # Content Summary
        report.append("\n" + "=" * 80)
        report.append("CONTENT SUMMARY")
        report.append("=" * 80)
        report.append(f"Page Title: {content.get('title', 'N/A')}")
        report.append(f"Meta Description: {content.get('meta_description', 'N/A')}")
        report.append(f"Author: {content.get('author', 'N/A')}")
        report.append(f"Publication Date: {content.get('publication_date', 'N/A')}")
        
        # Statistics
        report.append("\n" + "=" * 80)
        report.append("CONTENT STATISTICS")
        report.append("=" * 80)
        report.append(f"Total Words: {analysis['total_words']}")
        report.append(f"Unique Words: {analysis['unique_words']}")
        report.append(f"Total Headings: {analysis['heading_count']}")
        report.append(f"Total Paragraphs: {analysis['paragraph_count']}")
        report.append(f"Total Links: {analysis['link_count']}")
        report.append(f"Total Images: {analysis['image_count']}")
        report.append(f"Avg Paragraph Length: {analysis['avg_paragraph_length']} words")
        
        # Healthcare Analysis
        if healthcare_analysis['detected_terms']:
            report.append("\n" + "=" * 80)
            report.append("DETECTED HEALTHCARE TERMS")
            report.append("=" * 80)
            for term, count in healthcare_analysis['detected_terms']:
                report.append(f"  • {term}: {count} occurrences")
        
        if healthcare_analysis['organizations']:
            report.append("\n" + "=" * 80)
            report.append("HEALTHCARE ORGANIZATIONS MENTIONED")
            report.append("=" * 80)
            for org in healthcare_analysis['organizations']:
                report.append(f"  • {org}")
        
        # Headings
        if content.get('headings'):
            report.append("\n" + "=" * 80)
            report.append("HEADINGS FOUND")
            report.append("=" * 80)
            
            for h1 in content['headings'].get('H1', []):
                report.append(f"\nH1: {h1}")
            
            for h2 in content['headings'].get('H2', [])[:20]:
                report.append(f"H2: {h2}")
            
            if len(content['headings'].get('H2', [])) > 20:
                report.append(f"... and {len(content['headings']['H2']) - 20} more H2 headings")
        
        # Keywords
        if analysis.get('keyword_frequency'):
            report.append("\n" + "=" * 80)
            report.append("TOP KEYWORDS")
            report.append("=" * 80)
            for keyword, freq in analysis['keyword_frequency']:
                report.append(f"  • {keyword}: {freq}")
        
        # Paragraphs
        if content.get('paragraphs'):
            report.append("\n" + "=" * 80)
            report.append("CONTENT EXCERPTS")
            report.append("=" * 80)
            for para in content['paragraphs'][:10]:
                report.append(f"\n{para[:200]}...")
            
            if len(content['paragraphs']) > 10:
                report.append(f"\n... and {len(content['paragraphs']) - 10} more paragraphs")
        
        # Links
        if content.get('links'):
            report.append("\n" + "=" * 80)
            report.append("EXTRACTED LINKS")
            report.append("=" * 80)
            for link in content['links'][:20]:
                report.append(f"  • {link['text'][:50]}: {link['url']}")
            
            if len(content['links']) > 20:
                report.append(f"\n... and {len(content['links']) - 20} more links")
        
        report.append("\n" + "=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    @staticmethod
    def generate_csv_report(url: str, content: Dict, analysis: Dict,
                          healthcare_analysis: Dict, filepath: str):
        """Generate CSV report"""
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Metadata
            writer.writerow(['METADATA'])
            writer.writerow(['URL', url])
            writer.writerow(['Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow(['Classification', healthcare_analysis['classification']])
            writer.writerow(['Healthcare Score', healthcare_analysis['healthcare_score']])
            
            # Content
            writer.writerow([])
            writer.writerow(['CONTENT SUMMARY'])
            writer.writerow(['Page Title', content.get('title', 'N/A')])
            writer.writerow(['Meta Description', content.get('meta_description', 'N/A')])
            writer.writerow(['Author', content.get('author', 'N/A')])
            writer.writerow(['Publication Date', content.get('publication_date', 'N/A')])
            
            # Statistics
            writer.writerow([])
            writer.writerow(['STATISTICS'])
            writer.writerow(['Total Words', analysis['total_words']])
            writer.writerow(['Unique Words', analysis['unique_words']])
            writer.writerow(['Headings', analysis['heading_count']])
            writer.writerow(['Paragraphs', analysis['paragraph_count']])
            writer.writerow(['Links', analysis['link_count']])
            writer.writerow(['Images', analysis['image_count']])
            
            # Keywords
            if analysis.get('keyword_frequency'):
                writer.writerow([])
                writer.writerow(['TOP KEYWORDS'])
                for keyword, freq in analysis['keyword_frequency']:
                    writer.writerow([keyword, freq])
            
            # Healthcare Terms
            if healthcare_analysis['detected_terms']:
                writer.writerow([])
                writer.writerow(['HEALTHCARE TERMS'])
                for term, count in healthcare_analysis['detected_terms']:
                    writer.writerow([term, count])


# ==================== DATA MANAGER ====================
class DataManager:
    """Manage application data and history"""
    
    def __init__(self, history_file: str = "scraper_history.json"):
        self.history_file = history_file
        self.history = self._load_history()
    
    def _load_history(self) -> List[Dict]:
        """Load search history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def add_to_history(self, url: str):
        """Add URL to history"""
        entry = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'visits': 1
        }
        
        # Check if URL already exists
        for item in self.history:
            if item['url'] == url:
                item['visits'] += 1
                item['timestamp'] = datetime.now().isoformat()
                break
        else:
            self.history.insert(0, entry)
        
        # Keep only last 50 entries
        self.history = self.history[:50]
        self._save_history()
    
    def _save_history(self):
        """Save history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2)
        except:
            pass
    
    def get_recent_urls(self, limit: int = 10) -> List[str]:
        """Get recent URLs from history"""
        return [item['url'] for item in self.history[:limit]]
    
    def clear_history(self):
        """Clear all history"""
        self.history = []
        self._save_history()


# ==================== MAIN APPLICATION ====================
class HealthcareResearchScraperApp:
    """Main GUI Application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Healthcare Research Web Scraper Pro")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Initialize components
        self.scraper = WebScraperEngine()
        self.data_manager = DataManager()
        self.current_content = None
        self.current_analysis = None
        self.dark_mode = False
        
        # Configure styles
        self.setup_styles()
        self.create_ui()
        self.apply_light_theme()
    
    def setup_styles(self):
        """Configure ttk styles"""
        self.style = ttk.Style(self.root)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        
        # Light theme styles
        self.style.configure("TFrame", background=Colors.BACKGROUND)
        self.style.configure("Title.TLabel", font=("Segoe UI", 24, "bold"))
        self.style.configure("Heading.TLabel", font=("Segoe UI", 14, "bold"))
        self.style.configure("Normal.TLabel", font=("Segoe UI", 10))
        self.style.configure("Small.TLabel", font=("Segoe UI", 9))
        
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=10)
        self.style.configure("Secondary.TButton", font=("Segoe UI", 10, "bold"), padding=10)
        
        self.style.configure("TEntry", font=("Segoe UI", 10), padding=8)
        self.style.configure("Treeview", rowheight=25, font=("Segoe UI", 9))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                             background=Colors.PRIMARY_DARK, foreground=Colors.SECONDARY)
        self.style.map("Treeview.Heading",
                       background=[('active', Colors.PRIMARY), ('pressed', Colors.PRIMARY_DARK)],
                       foreground=[('active', Colors.SECONDARY), ('pressed', Colors.SECONDARY)])
        self.style.configure("History.Treeview", rowheight=25, font=("Segoe UI", 9),
                             background=Colors.SURFACE, fieldbackground=Colors.SURFACE,
                             foreground=Colors.TEXT_PRIMARY, bordercolor=Colors.BORDER,
                             lightcolor=Colors.BORDER, darkcolor=Colors.BORDER)
        self.style.configure("History.Treeview.Heading", font=("Segoe UI", 10, "bold"),
                             background=Colors.PRIMARY_DARK, foreground=Colors.SECONDARY,
                             relief="raised", borderwidth=1)
        self.style.map("History.Treeview.Heading",
                       background=[('active', Colors.PRIMARY), ('pressed', Colors.PRIMARY_DARK),
                                   ('!disabled', Colors.PRIMARY_DARK)],
                       foreground=[('active', Colors.SECONDARY), ('pressed', Colors.SECONDARY),
                                   ('!disabled', Colors.SECONDARY)])
    
    def create_ui(self):
        """Create main UI"""
        # Main container
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)
        
        # Header with theme toggle
        self.create_header()
        
        # Content area with notebook
        self.create_content_area()
    
    def create_header(self):
        """Create application header"""
        header = tk.Frame(self.root)
        header.pack(fill="x", padx=0, pady=0)
        
        # Title and subtitle
        title_frame = tk.Frame(header)
        title_frame.pack(fill="x", padx=25, pady=(20, 5))
        
        tk.Label(title_frame, text="Healthcare Research Web Scraper Pro", 
                font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(title_frame, text="Extract, analyze, and export healthcare content with advanced AI-powered insights",
                font=("Segoe UI", 10), fg=Colors.TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))
        
        # Control bar
        control_frame = tk.Frame(header)
        control_frame.pack(fill="x", padx=25, pady=(0, 15))
        
        tk.Button(control_frame, text="🌙 Dark Mode", command=self.toggle_theme,
                 font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(side="right", padx=(5, 0))
        tk.Button(control_frame, text="🗑️ Clear History", command=self.clear_history,
                 font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(side="right", padx=5)
    
    def create_content_area(self):
        """Create main content area with notebook"""
        # Notebook for tabs
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Tab 1: Scraper
        self.create_scraper_tab(notebook)
        
        # Tab 2: Results
        self.create_results_tab(notebook)
        
        # Tab 3: Analysis
        self.create_analysis_tab(notebook)
        
        # Tab 4: History
        self.create_history_tab(notebook)
    
    def create_scraper_tab(self, notebook):
        """Create scraper input tab"""
        frame = ttk.Frame(notebook, padding=20)
        notebook.add(frame, text="🔍 Scraper")
        
        # URL Input Section
        url_label = tk.Label(frame, text="Website URL", font=("Segoe UI", 12, "bold"))
        url_label.pack(anchor="w", pady=(0, 8))
        
        url_frame = tk.Frame(frame)
        url_frame.pack(fill="x", pady=(0, 15))
        
        self.url_entry = ttk.Entry(url_frame, width=70)
        self.url_entry.pack(fill="x", side="left", padx=(0, 10))
        self.url_entry.bind('<Return>', lambda e: self.start_scraping())
        
        tk.Button(url_frame, text="Paste", command=self.paste_from_clipboard,
                 font=("Segoe UI", 10), relief="flat", padx=10).pack(side="left")
        
        # Options Section
        options_label = tk.Label(frame, text="Scraping Options", font=("Segoe UI", 12, "bold"))
        options_label.pack(anchor="w", pady=(20, 10))
        
        options_frame = tk.Frame(frame)
        options_frame.pack(fill="x", pady=(0, 15))
        
        self.extract_titles_var = tk.BooleanVar(value=True)
        self.extract_headings_var = tk.BooleanVar(value=True)
        self.extract_paragraphs_var = tk.BooleanVar(value=True)
        self.extract_links_var = tk.BooleanVar(value=True)
        self.extract_images_var = tk.BooleanVar(value=True)
        self.healthcare_mode_var = tk.BooleanVar(value=True)
        
        tk.Checkbutton(options_frame, text="Extract Title & Meta", 
                      variable=self.extract_titles_var, font=("Segoe UI", 10)).pack(anchor="w", pady=4)
        tk.Checkbutton(options_frame, text="Extract Headings", 
                      variable=self.extract_headings_var, font=("Segoe UI", 10)).pack(anchor="w", pady=4)
        tk.Checkbutton(options_frame, text="Extract Paragraphs", 
                      variable=self.extract_paragraphs_var, font=("Segoe UI", 10)).pack(anchor="w", pady=4)
        tk.Checkbutton(options_frame, text="Extract Links", 
                      variable=self.extract_links_var, font=("Segoe UI", 10)).pack(anchor="w", pady=4)
        tk.Checkbutton(options_frame, text="Extract Images", 
                      variable=self.extract_images_var, font=("Segoe UI", 10)).pack(anchor="w", pady=4)
        tk.Checkbutton(options_frame, text="Healthcare Analysis Mode (Detect medical content)", 
                      variable=self.healthcare_mode_var, font=("Segoe UI", 10, "bold"),
                      fg=Colors.ACCENT_DARK).pack(anchor="w", pady=8)
        
        # Action Buttons
        button_frame = tk.Frame(frame)
        button_frame.pack(fill="x", pady=20)
        
        tk.Button(button_frame, text="🚀 Start Scraping", command=self.start_scraping,
                 font=("Segoe UI", 12, "bold"), bg=Colors.PRIMARY, fg="white",
                 padx=20, pady=10, relief="flat", cursor="hand2").pack(side="left", padx=(0, 10))
        
        tk.Button(button_frame, text="⏸️ Cancel", command=self.cancel_scraping,
                 font=("Segoe UI", 11), bg=Colors.TEXT_SECONDARY, fg="white",
                 padx=15, pady=10, relief="flat").pack(side="left")
        
        # Progress bar
        self.progress = ttk.Progressbar(frame, mode='indeterminate')
        self.progress.pack(fill="x", pady=20)
        
        # Status label
        self.status_label = tk.Label(frame, text="Ready to scrape. Enter a URL and click 'Start Scraping'",
                                    font=("Segoe UI", 10), fg=Colors.TEXT_SECONDARY)
        self.status_label.pack(anchor="w", pady=(10, 0))
        
        # Recent searches
        recent_label = tk.Label(frame, text="Recent Searches", font=("Segoe UI", 12, "bold"))
        recent_label.pack(anchor="w", pady=(30, 10))
        
        recent_frame = tk.Frame(frame)
        recent_frame.pack(fill="x", pady=(0, 15))
        
        self.recent_var = tk.StringVar(value="")
        recent_combo = ttk.Combobox(recent_frame, textvariable=self.recent_var,
                                   values=self.data_manager.get_recent_urls(),
                                   state="readonly", width=70)
        recent_combo.pack(fill="x", side="left", padx=(0, 10))
        recent_combo.bind('<<ComboboxSelected>>', self.load_recent_url)
        
        tk.Button(recent_frame, text="Load", command=self.load_recent_url_button,
                 font=("Segoe UI", 10), relief="flat", padx=10).pack(side="left")
    
    def create_results_tab(self, notebook):
        """Create results display tab"""
        frame = ttk.Frame(notebook, padding=20)
        notebook.add(frame, text="📄 Results")
        
        # Search and filter
        search_frame = tk.Frame(frame)
        search_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(search_frame, text="Search in Results:", font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=50)
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        search_entry.bind('<Return>', lambda e: self.search_results())
        
        tk.Button(search_frame, text="🔍 Search", command=self.search_results,
                 font=("Segoe UI", 10), relief="flat", padx=10).pack(side="left", padx=(0, 5))
        
        tk.Button(search_frame, text="Clear", command=self.clear_search,
                 font=("Segoe UI", 10), relief="flat", padx=10).pack(side="left")
        
        # Results display
        self.results_text = scrolledtext.ScrolledText(frame, wrap="word", font=("Consolas", 10),
                                                     height=30, bg=Colors.SURFACE, fg=Colors.TEXT_PRIMARY)
        self.results_text.pack(fill="both", expand=True, pady=(15, 0))
        
        # Configure text tags for highlighting
        self.results_text.tag_config("highlight", background=Colors.ACCENT_DARK, foreground="white")
        self.results_text.tag_config("medical", background="#FFE082", foreground="#F57F17")
        
        # Export buttons
        export_frame = tk.Frame(frame)
        export_frame.pack(fill="x", pady=(15, 0))
        
        tk.Button(export_frame, text="💾 Export as TXT", command=self.export_txt,
                 font=("Segoe UI", 10, "bold"), bg=Colors.SUCCESS, fg="white",
                 padx=15, pady=8, relief="flat").pack(side="left", padx=(0, 10))
        
        tk.Button(export_frame, text="📊 Export as CSV", command=self.export_csv,
                 font=("Segoe UI", 10, "bold"), bg=Colors.WARNING, fg="white",
                 padx=15, pady=8, relief="flat").pack(side="left", padx=(0, 10))
        
        tk.Button(export_frame, text="📋 Copy to Clipboard", command=self.copy_results,
                 font=("Segoe UI", 10), bg=Colors.TEXT_SECONDARY, fg="white",
                 padx=15, pady=8, relief="flat").pack(side="left")
    
    def create_analysis_tab(self, notebook):
        """Create content analysis tab"""
        frame = ttk.Frame(notebook, padding=20)
        notebook.add(frame, text="📊 Analysis")
        
        # Analysis display
        self.analysis_text = scrolledtext.ScrolledText(frame, wrap="word", font=("Consolas", 10),
                                                      height=35, bg=Colors.SURFACE, fg=Colors.TEXT_PRIMARY)
        self.analysis_text.pack(fill="both", expand=True)
    
    def create_history_tab(self, notebook):
        """Create search history tab"""
        frame = ttk.Frame(notebook, padding=20)
        notebook.add(frame, text="⏰ History")
        
        header_label = tk.Label(frame, text="Search History", font=("Segoe UI", 14, "bold"),
                                bg=Colors.PRIMARY_LIGHT, fg=Colors.DARK_TEXT,
                                anchor="w", padx=10, pady=8)
        header_label.pack(fill="x", pady=(0, 10))
        
        subheading_label = tk.Label(frame, text="Your recent scraped URLs are listed below.",
                                    font=("Segoe UI", 10), bg=Colors.PRIMARY_LIGHT,
                                    fg=Colors.TEXT_PRIMARY, anchor="w", padx=10, pady=5)
        subheading_label.pack(fill="x", pady=(0, 15))
        
        # History display with treeview
        columns = ('URL', 'Visits', 'Last Visited')
        self.history_tree = ttk.Treeview(frame, columns=columns, height=20,
                                         show='headings', style="History.Treeview")
        
        self.history_tree.heading('URL', text='URL')
        self.history_tree.heading('Visits', text='Visits')
        self.history_tree.heading('Last Visited', text='Last Visited')
        
        self.history_tree.column('URL', width=600, anchor='w')
        self.history_tree.column('Visits', width=80, anchor='center')
        self.history_tree.column('Last Visited', width=200, anchor='center')
        
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscroll=scrollbar.set)
        
        self.history_tree.pack(fill="both", expand=True, side="left")
        scrollbar.pack(fill="y", side="right")
        
        # Buttons
        button_frame = tk.Frame(frame)
        button_frame.pack(fill="x", pady=(15, 0))
        
        tk.Button(button_frame, text="🔄 Refresh", command=self.refresh_history,
                 font=("Segoe UI", 10), relief="flat", padx=10).pack(side="left", padx=(0, 5))
        
        tk.Button(button_frame, text="🗑️ Clear All", command=self.clear_all_history,
                 font=("Segoe UI", 10), relief="flat", padx=10).pack(side="left")
        
        self.refresh_history()
    
    def start_scraping(self):
        """Start web scraping in separate thread"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Warning", "Please enter a URL")
            return
        
        # Disable controls
        self.url_entry.config(state="disabled")
        self.progress.start()
        self.status_label.config(text="Scraping in progress...", fg=Colors.WARNING)
        
        # Start scraping in separate thread
        thread = threading.Thread(target=self._scrape_worker, args=(url,))
        thread.daemon = True
        thread.start()
    
    def _scrape_worker(self, url: str):
        """Worker thread for scraping"""
        try:
            self.status_label.config(text="Fetching webpage...", fg=Colors.TEXT_SECONDARY)
            soup, actual_url = self.scraper.fetch_webpage(url)
            
            # Extract content
            self.current_content = {
                'url': actual_url,
                'title': self.scraper.extract_page_title(soup),
                'meta_description': self.scraper.extract_meta_description(soup),
                'author': self.scraper.extract_author(soup),
                'publication_date': self.scraper.extract_publication_date(soup),
                'headings': self.scraper.extract_headings(soup) if self.extract_headings_var.get() else {},
                'paragraphs': self.scraper.extract_paragraphs(soup) if self.extract_paragraphs_var.get() else [],
                'links': self.scraper.extract_links(soup, actual_url) if self.extract_links_var.get() else [],
                'images': self.scraper.extract_images(soup, actual_url) if self.extract_images_var.get() else [],
            }
            
            # Analyze content
            self.current_analysis = ContentAnalyzer.analyze_content(self.current_content)
            
            # Healthcare analysis if enabled
            if self.healthcare_mode_var.get():
                healthcare_analysis = ContentAnalyzer.detect_healthcare_content(self.current_content)
            else:
                healthcare_analysis = {
                    'healthcare_score': 0,
                    'is_research': False,
                    'detected_terms': [],
                    'organizations': [],
                    'classification': 'General Content'
                }
            
            self.current_content['healthcare_analysis'] = healthcare_analysis
            
            # Display results
            self.display_results()
            self.display_analysis()
            
            # Add to history
            self.data_manager.add_to_history(actual_url)
            
            self.status_label.config(
                text=f"✅ Scraping completed successfully! | {self.current_analysis['total_words']} words found",
                fg=Colors.SUCCESS
            )
            
        except Exception as e:
            self.status_label.config(text=f"❌ Error: {str(e)}", fg=Colors.ERROR)
            messagebox.showerror("Scraping Error", f"Failed to scrape website:\n{str(e)}")
        
        finally:
            self.progress.stop()
            self.url_entry.config(state="normal")
    
    def display_results(self):
        """Display scraped content in results tab"""
        self.results_text.config(state="normal")
        self.results_text.delete(1.0, "end")
        
        if not self.current_content:
            return
        
        # Format and display content
        report = ReportGenerator.generate_text_report(
            self.current_content['url'],
            self.current_content,
            self.current_analysis,
            self.current_content.get('healthcare_analysis', {})
        )
        
        self.results_text.insert("end", report)
        self.results_text.config(state="disabled")
    
    def display_analysis(self):
        """Display content analysis"""
        self.analysis_text.config(state="normal")
        self.analysis_text.delete(1.0, "end")
        
        if not self.current_analysis:
            return
        
        analysis_report = []
        analysis_report.append("=" * 80)
        analysis_report.append("COMPREHENSIVE CONTENT ANALYSIS")
        analysis_report.append("=" * 80)
        
        analysis_report.append(f"\n📊 STATISTICS")
        analysis_report.append(f"{'─' * 80}")
        analysis_report.append(f"Total Words: {self.current_analysis['total_words']}")
        analysis_report.append(f"Unique Words: {self.current_analysis['unique_words']}")
        analysis_report.append(f"Total Headings: {self.current_analysis['heading_count']}")
        analysis_report.append(f"Total Paragraphs: {self.current_analysis['paragraph_count']}")
        analysis_report.append(f"Total Links: {self.current_analysis['link_count']}")
        analysis_report.append(f"Total Images: {self.current_analysis['image_count']}")
        analysis_report.append(f"Average Paragraph Length: {self.current_analysis['avg_paragraph_length']} words")
        
        # Healthcare Analysis
        if self.current_content.get('healthcare_analysis'):
            hc = self.current_content['healthcare_analysis']
            analysis_report.append(f"\n🏥 HEALTHCARE ANALYSIS")
            analysis_report.append(f"{'─' * 80}")
            analysis_report.append(f"Classification: {hc['classification']}")
            analysis_report.append(f"Healthcare Content Score: {hc['healthcare_score']}/100")
            analysis_report.append(f"Research Article: {'Yes' if hc['is_research'] else 'No'}")
        
        # Top Keywords
        if self.current_analysis.get('keyword_frequency'):
            analysis_report.append(f"\n🔑 TOP KEYWORDS")
            analysis_report.append(f"{'─' * 80}")
            for keyword, freq in self.current_analysis['keyword_frequency']:
                analysis_report.append(f"  {keyword:20} → {freq:3} occurrences")
        
        # Healthcare Terms
        if self.current_content.get('healthcare_analysis', {}).get('detected_terms'):
            analysis_report.append(f"\n💊 DETECTED HEALTHCARE TERMS")
            analysis_report.append(f"{'─' * 80}")
            for term, count in self.current_content['healthcare_analysis']['detected_terms']:
                analysis_report.append(f"  {term:30} → {count:3} occurrences")
        
        # Organizations
        if self.current_content.get('healthcare_analysis', {}).get('organizations'):
            analysis_report.append(f"\n🏢 HEALTHCARE ORGANIZATIONS MENTIONED")
            analysis_report.append(f"{'─' * 80}")
            for org in self.current_content['healthcare_analysis']['organizations']:
                analysis_report.append(f"  • {org}")
        
        self.analysis_text.insert("end", "\n".join(analysis_report))
        self.analysis_text.config(state="disabled")
    
    def search_results(self):
        """Search in results"""
        search_term = self.search_var.get().lower()
        
        if not search_term:
            return
        
        # Remove previous highlights
        self.results_text.tag_remove("highlight", "1.0", "end")
        
        # Search and highlight
        idx = "1.0"
        count = 0
        while True:
            idx = self.results_text.search(search_term, idx, nocase=True, stopindex="end")
            if not idx:
                break
            end_idx = f"{idx}+{len(search_term)}c"
            self.results_text.tag_add("highlight", idx, end_idx)
            idx = end_idx
            count += 1
        
        if count == 0:
            messagebox.showinfo("Search", "No results found")
        else:
            messagebox.showinfo("Search", f"Found {count} matches")
    
    def clear_search(self):
        """Clear search highlighting"""
        self.results_text.tag_remove("highlight", "1.0", "end")
        self.search_var.set("")
    
    def export_txt(self):
        """Export results as TXT"""
        if not self.current_content:
            messagebox.showwarning("Warning", "No content to export")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if filepath:
            try:
                report = ReportGenerator.generate_text_report(
                    self.current_content['url'],
                    self.current_content,
                    self.current_analysis,
                    self.current_content.get('healthcare_analysis', {})
                )
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(report)
                
                messagebox.showinfo("Success", f"Report saved to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export:\n{str(e)}")
    
    def export_csv(self):
        """Export results as CSV"""
        if not self.current_content:
            messagebox.showwarning("Warning", "No content to export")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        
        if filepath:
            try:
                ReportGenerator.generate_csv_report(
                    self.current_content['url'],
                    self.current_content,
                    self.current_analysis,
                    self.current_content.get('healthcare_analysis', {}),
                    filepath
                )
                
                messagebox.showinfo("Success", f"Report saved to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export:\n{str(e)}")
    
    def copy_results(self):
        """Copy results to clipboard"""
        content = self.results_text.get("1.0", "end-1c")
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        messagebox.showinfo("Success", "Results copied to clipboard")
    
    def paste_from_clipboard(self):
        """Paste URL from clipboard"""
        try:
            url = self.root.clipboard_get()
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, url)
        except:
            messagebox.showwarning("Warning", "Could not paste from clipboard")
    
    def cancel_scraping(self):
        """Cancel ongoing scraping"""
        self.progress.stop()
        self.url_entry.config(state="normal")
        self.status_label.config(text="Scraping cancelled", fg=Colors.TEXT_SECONDARY)
    
    def refresh_history(self):
        """Refresh history display"""
        self.history_tree.delete(*self.history_tree.get_children())
        
        for item in self.data_manager.history:
            last_visit = item['timestamp'][:10]
            self.history_tree.insert('', 'end', values=(
                item['url'],
                item['visits'],
                last_visit
            ))
    
    def clear_history(self):
        """Clear search history"""
        if messagebox.askyesno("Confirm", "Clear recent searches?"):
            self.data_manager.clear_history()
            self.url_entry.delete(0, "end")
            messagebox.showinfo("Success", "History cleared")
    
    def clear_all_history(self):
        """Clear all history"""
        if messagebox.askyesno("Confirm", "Clear all search history?"):
            self.data_manager.clear_history()
            self.refresh_history()
            messagebox.showinfo("Success", "All history cleared")
    
    def load_recent_url(self, event=None):
        """Load URL from recent searches"""
        url = self.recent_var.get()
        if url:
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, url)
    
    def load_recent_url_button(self):
        """Load URL button click handler"""
        self.load_recent_url()
    
    def toggle_theme(self):
        """Toggle between light and dark theme"""
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            self.apply_dark_theme()
        else:
            self.apply_light_theme()
    
    def apply_light_theme(self):
        """Apply light theme"""
        self.root.configure(bg=Colors.BACKGROUND)
        
        self.style.configure("TFrame", background=Colors.BACKGROUND)
        self.style.configure("TLabel", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY)
        self.style.configure("Title.TLabel", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY)
        self.style.configure("Heading.TLabel", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY)
        self.style.configure("Normal.TLabel", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY)
        self.style.configure("Small.TLabel", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY)
        
        self.style.configure("TEntry", fieldbackground=Colors.SURFACE, foreground=Colors.TEXT_PRIMARY)
        self.style.configure("TCheckbutton", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY)
        self.style.configure("Treeview", background=Colors.SURFACE, foreground=Colors.TEXT_PRIMARY, 
                           fieldbackground=Colors.SURFACE)
        self.style.configure("Treeview.Heading", background=Colors.PRIMARY_DARK, foreground=Colors.SECONDARY,
                             relief="raised", borderwidth=1)
        self.style.map("Treeview.Heading",
                       background=[('active', Colors.PRIMARY), ('pressed', Colors.PRIMARY_DARK),
                                   ('!disabled', Colors.PRIMARY_DARK)],
                       foreground=[('active', Colors.SECONDARY), ('pressed', Colors.SECONDARY),
                                   ('!disabled', Colors.SECONDARY)])
        self.style.configure("History.Treeview.Heading", background=Colors.PRIMARY_DARK, foreground=Colors.SECONDARY,
                             relief="raised", borderwidth=1)
        self.style.map("History.Treeview.Heading",
                       background=[('active', Colors.PRIMARY), ('pressed', Colors.PRIMARY_DARK),
                                   ('!disabled', Colors.PRIMARY_DARK)],
                       foreground=[('active', Colors.SECONDARY), ('pressed', Colors.SECONDARY),
                                   ('!disabled', Colors.SECONDARY)])
    
    def apply_dark_theme(self):
        """Apply dark theme"""
        self.root.configure(bg=Colors.DARK_BG)
        
        self.style.configure("TFrame", background=Colors.DARK_BG)
        self.style.configure("TLabel", background=Colors.DARK_BG, foreground=Colors.DARK_TEXT)
        self.style.configure("Title.TLabel", background=Colors.DARK_BG, foreground=Colors.DARK_TEXT)
        self.style.configure("Heading.TLabel", background=Colors.DARK_BG, foreground=Colors.DARK_TEXT)
        self.style.configure("Normal.TLabel", background=Colors.DARK_BG, foreground=Colors.DARK_TEXT)
        self.style.configure("Small.TLabel", background=Colors.DARK_BG, foreground=Colors.DARK_TEXT)
        
        self.style.configure("TEntry", fieldbackground=Colors.DARK_SURFACE, foreground=Colors.DARK_TEXT)
        self.style.configure("TCheckbutton", background=Colors.DARK_BG, foreground=Colors.DARK_TEXT)
        self.style.configure("Treeview", background=Colors.DARK_SURFACE, foreground=Colors.DARK_TEXT,
                           fieldbackground=Colors.DARK_SURFACE)
        self.style.configure("Treeview.Heading", background=Colors.PRIMARY_DARK, foreground=Colors.SECONDARY,
                             relief="raised", borderwidth=1)
        self.style.map("Treeview.Heading",
                       background=[('active', Colors.PRIMARY), ('pressed', Colors.PRIMARY_DARK),
                                   ('!disabled', Colors.PRIMARY_DARK)],
                       foreground=[('active', Colors.SECONDARY), ('pressed', Colors.SECONDARY),
                                   ('!disabled', Colors.SECONDARY)])
        self.style.configure("History.Treeview.Heading", background=Colors.PRIMARY_DARK, foreground=Colors.SECONDARY,
                             relief="raised", borderwidth=1)
        self.style.map("History.Treeview.Heading",
                       background=[('active', Colors.PRIMARY), ('pressed', Colors.PRIMARY_DARK),
                                   ('!disabled', Colors.PRIMARY_DARK)],
                       foreground=[('active', Colors.SECONDARY), ('pressed', Colors.SECONDARY),
                                   ('!disabled', Colors.SECONDARY)])


# ==================== MAIN EXECUTION ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = HealthcareResearchScraperApp(root)
    root.mainloop()

