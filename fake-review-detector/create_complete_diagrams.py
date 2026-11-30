import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Ellipse
import numpy as np

# Create directory for all diagrams
import os
os.makedirs('docs/figures/diagrams', exist_ok=True)

def create_dfd_level_0():
    """Figure 4.2 - DFD Level 0 (Context Diagram)"""
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # Central system circle
    system_circle = Circle((5, 4), 1.5, facecolor='lightblue', edgecolor='blue', linewidth=3)
    ax.add_patch(system_circle)
    ax.text(5, 4, 'Fake Review\nDetector\nSystem', ha='center', va='center', 
           fontsize=12, fontweight='bold')
    
    # External entities
    entities = [
        (1.5, 6.5, 'User'),
        (8.5, 6.5, 'Amazon\nWebsite'),
        (1.5, 1.5, 'Admin'),
        (8.5, 1.5, 'Cache\nDatabase')
    ]
    
    for x, y, label in entities:
        entity_rect = FancyBboxPatch((x-0.6, y-0.4), 1.2, 0.8, boxstyle="round,pad=0.1", 
                                    facecolor='lightgreen', edgecolor='green', linewidth=2)
        ax.add_patch(entity_rect)
        ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Data flows with labels
    flows = [
        (2.1, 6.5, 3.8, 5.2, 'Product URL'),
        (6.2, 5.2, 7.9, 6.5, 'Review Data'),
        (2.1, 1.5, 3.8, 2.8, 'System Config'),
        (6.2, 2.8, 7.9, 1.5, 'Cached Results'),
        (3.8, 4.8, 2.1, 6.1, 'Analysis Results'),
        (6.2, 3.2, 7.9, 1.9, 'Store Results')
    ]
    
    for x1, y1, x2, y2, label in flows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='->', color='red', lw=2))
        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mid_x, mid_y + 0.2, label, ha='center', va='center', fontsize=9,
               bbox=dict(boxstyle="round,pad=0.2", facecolor='yellow', alpha=0.7))
    
    ax.set_title('Fig 4.2 - DFD Level 0 (Context Diagram)\nSystem Data Flow Overview', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_4_2_dfd_level_0.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_use_case_diagram():
    """Figure 4.4 - Use Case Diagram"""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # System boundary
    system_rect = Rectangle((3, 1), 6, 8, fill=False, edgecolor='black', linewidth=3)
    ax.add_patch(system_rect)
    ax.text(6, 9.3, 'Fake Review Detector System', ha='center', va='center', 
           fontsize=14, fontweight='bold')
    
    # Actors
    actors = [
        (1, 7, 'User'),
        (1, 4, 'Admin'),
        (11, 5.5, 'Amazon\nAPI')
    ]
    
    for x, y, label in actors:
        # Draw stick figure for human actors
        if 'API' not in label:
            ax.plot([x, x], [y-0.3, y+0.1], 'k-', linewidth=2)  # body
            ax.add_patch(Circle((x, y+0.3), 0.1, facecolor='white', edgecolor='black'))  # head
            ax.plot([x-0.2, x+0.2], [y, y], 'k-', linewidth=2)  # arms
            ax.plot([x-0.15, x, x+0.15], [y-0.5, y-0.3, y-0.5], 'k-', linewidth=2)  # legs
        else:
            # Draw rectangle for external system
            actor_rect = Rectangle((x-0.3, y-0.3), 0.6, 0.6, facecolor='lightgray', 
                                 edgecolor='black', linewidth=2)
            ax.add_patch(actor_rect)
        
        ax.text(x, y-0.8, label, ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Use cases (ellipses)
    use_cases = [
        (4.5, 8, 'Enter Product URL'),
        (6, 7, 'Analyze Reviews'),
        (7.5, 6, 'View Results'),
        (4.5, 5, 'Generate Report'),
        (6, 4, 'Configure System'),
        (7.5, 3, 'View Analytics'),
        (5.5, 2, 'Manage Cache')
    ]
    
    for x, y, label in use_cases:
        ellipse = Ellipse((x, y), 1.5, 0.6, facecolor='lightblue', edgecolor='blue', linewidth=2)
        ax.add_patch(ellipse)
        ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
    
    # Associations (lines between actors and use cases)
    associations = [
        (1.2, 7, 3.7, 8),      # User -> Enter URL
        (1.2, 7, 5.2, 7),      # User -> Analyze
        (1.2, 7, 6.7, 6),      # User -> View Results
        (1.2, 4, 3.7, 5),      # Admin -> Generate Report
        (1.2, 4, 5.2, 4),      # Admin -> Configure
        (1.2, 4, 6.7, 3),      # Admin -> Analytics
        (1.2, 4, 4.7, 2),      # Admin -> Manage Cache
        (10.8, 5.5, 6.8, 7),   # API -> Analyze
    ]
    
    for x1, y1, x2, y2 in associations:
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=1.5)
    
    ax.set_title('Fig 4.4 - Use Case Diagram\nSystem Functionality Overview', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_4_4_use_case_diagram.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_class_diagram():
    """Figure 4.6 - Class Diagram"""
    fig, ax = plt.subplots(figsize=(16, 12))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 12)
    ax.axis('off')
    
    # Class definitions
    classes = [
        {
            'name': 'ReviewAnalyzer',
            'pos': (2, 9),
            'attributes': [
                '- model: MLModel',
                '- vectorizer: TfidfVectorizer',
                '- confidence_threshold: float'
            ],
            'methods': [
                '+ analyze_reviews(reviews: List)',
                '+ preprocess_text(text: str)',
                '+ calculate_confidence(prediction)',
                '+ generate_recommendation(results)'
            ]
        },
        {
            'name': 'ProductReviewScraper',
            'pos': (8, 9),
            'attributes': [
                '- session: CloudScraper',
                '- headers: Dict',
                '- cache_dir: str'
            ],
            'methods': [
                '+ scrape_product_reviews(url: str)',
                '+ extract_asin(url: str)',
                '+ parse_reviews(html: str)',
                '+ handle_errors(response)'
            ]
        },
        {
            'name': 'FakeDetector',
            'pos': (14, 9),
            'attributes': [
                '- model_path: str',
                '- vectorizer_path: str',
                '- loaded_model: object'
            ],
            'methods': [
                '+ load_model()',
                '+ predict(text: str)',
                '+ predict_batch(texts: List)',
                '+ get_feature_importance()'
            ]
        },
        {
            'name': 'FlaskApp',
            'pos': (2, 5),
            'attributes': [
                '- app: Flask',
                '- cors: CORS',
                '- logger: Logger'
            ],
            'methods': [
                '+ index()',
                '+ analyze_product()',
                '+ handle_errors()',
                '+ run_server()'
            ]
        },
        {
            'name': 'CacheManager',
            'pos': (8, 5),
            'attributes': [
                '- cache_dir: str',
                '- max_age: int'
            ],
            'methods': [
                '+ get_cached_result(key: str)',
                '+ store_result(key: str, data)',
                '+ clear_expired_cache()',
                '+ generate_cache_key(url: str)'
            ]
        },
        {
            'name': 'Review',
            'pos': (14, 5),
            'attributes': [
                '- text: str',
                '- rating: int',
                '- date: datetime',
                '- reviewer: str'
            ],
            'methods': [
                '+ __init__(text, rating, date)',
                '+ to_dict()',
                '+ validate()',
                '+ clean_text()'
            ]
        },
        {
            'name': 'AnalysisResult',
            'pos': (5, 1),
            'attributes': [
                '- prediction: str',
                '- confidence: float',
                '- features: Dict',
                '- timestamp: datetime'
            ],
            'methods': [
                '+ __init__(prediction, confidence)',
                '+ to_json()',
                '+ get_summary()',
                '+ is_fake()'
            ]
        },
        {
            'name': 'Config',
            'pos': (11, 1),
            'attributes': [
                '- MODEL_PATH: str',
                '- CACHE_DIR: str',
                '- DEBUG: bool'
            ],
            'methods': [
                '+ load_config()',
                '+ get_setting(key: str)',
                '+ validate_config()'
            ]
        }
    ]
    
    # Draw classes
    for cls in classes:
        x, y = cls['pos']
        
        # Calculate box height based on content
        content_lines = 1 + len(cls['attributes']) + 1 + len(cls['methods'])
        box_height = max(2.5, content_lines * 0.15 + 0.5)
        
        # Class rectangle
        class_rect = FancyBboxPatch((x-1, y-box_height/2), 2, box_height, 
                                   boxstyle="round,pad=0.05", 
                                   facecolor='lightblue', edgecolor='blue', linewidth=2)
        ax.add_patch(class_rect)
        
        # Class name
        ax.text(x, y + box_height/2 - 0.2, cls['name'], ha='center', va='center', 
               fontsize=11, fontweight='bold')
        
        # Separator line
        ax.plot([x-0.9, x+0.9], [y + box_height/2 - 0.4, y + box_height/2 - 0.4], 'k-', linewidth=1)
        
        # Attributes
        attr_y = y + box_height/2 - 0.6
        for attr in cls['attributes']:
            ax.text(x-0.8, attr_y, attr, ha='left', va='center', fontsize=8)
            attr_y -= 0.15
        
        # Separator line
        ax.plot([x-0.9, x+0.9], [attr_y + 0.05, attr_y + 0.05], 'k-', linewidth=1)
        
        # Methods
        method_y = attr_y - 0.1
        for method in cls['methods']:
            ax.text(x-0.8, method_y, method, ha='left', va='center', fontsize=8)
            method_y -= 0.15
    
    # Relationships (simplified)
    relationships = [
        (3, 9, 7, 9),      # ReviewAnalyzer -> ProductReviewScraper
        (9, 9, 13, 9),     # ProductReviewScraper -> FakeDetector
        (2, 7.5, 2, 6.5),  # ReviewAnalyzer -> FlaskApp
        (8, 7.5, 8, 6.5),  # ProductReviewScraper -> CacheManager
        (13, 7.5, 13, 6.5), # FakeDetector -> Review
        (5, 3.5, 5, 2.5),  # FlaskApp -> AnalysisResult
        (11, 3.5, 11, 2.5), # CacheManager -> Config
    ]
    
    for x1, y1, x2, y2 in relationships:
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=1.5)
        # Add arrowhead
        ax.plot(x2, y2, 'k>', markersize=6)
    
    ax.set_title('Fig 4.6 - Class Diagram\nSystem Object-Oriented Design', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_4_6_class_diagram.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_er_diagram():
    """Figure 4.7 - ER Diagram (Database Schema)"""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Entity tables
    tables = [
        {
            'name': 'Users',
            'pos': (3, 8),
            'fields': [
                'user_id (PK)',
                'username',
                'email',
                'created_at',
                'last_login'
            ]
        },
        {
            'name': 'Products',
            'pos': (8, 8),
            'fields': [
                'product_id (PK)',
                'asin',
                'title',
                'url',
                'category',
                'scraped_at'
            ]
        },
        {
            'name': 'Reviews',
            'pos': (3, 5),
            'fields': [
                'review_id (PK)',
                'product_id (FK)',
                'text',
                'rating',
                'reviewer_name',
                'review_date'
            ]
        },
        {
            'name': 'Predictions',
            'pos': (8, 5),
            'fields': [
                'prediction_id (PK)',
                'review_id (FK)',
                'user_id (FK)',
                'prediction',
                'confidence',
                'model_version',
                'predicted_at'
            ]
        },
        {
            'name': 'Cache',
            'pos': (11, 8),
            'fields': [
                'cache_id (PK)',
                'cache_key',
                'data',
                'created_at',
                'expires_at'
            ]
        },
        {
            'name': 'Models',
            'pos': (11, 5),
            'fields': [
                'model_id (PK)',
                'model_name',
                'version',
                'accuracy',
                'created_at',
                'is_active'
            ]
        },
        {
            'name': 'Logs',
            'pos': (5.5, 2),
            'fields': [
                'log_id (PK)',
                'user_id (FK)',
                'action',
                'details',
                'timestamp',
                'ip_address'
            ]
        }
    ]
    
    # Draw tables
    for table in tables:
        x, y = table['pos']
        table_height = len(table['fields']) * 0.3 + 0.5
        
        # Table rectangle
        table_rect = FancyBboxPatch((x-1, y-table_height/2), 2, table_height, 
                                   boxstyle="round,pad=0.05", 
                                   facecolor='lightyellow', edgecolor='orange', linewidth=2)
        ax.add_patch(table_rect)
        
        # Table name
        ax.text(x, y + table_height/2 - 0.2, table['name'], ha='center', va='center', 
               fontsize=12, fontweight='bold', color='darkred')
        
        # Separator line
        ax.plot([x-0.9, x+0.9], [y + table_height/2 - 0.35, y + table_height/2 - 0.35], 'k-', linewidth=1)
        
        # Fields
        field_y = y + table_height/2 - 0.55
        for field in table['fields']:
            if '(PK)' in field:
                ax.text(x, field_y, field, ha='center', va='center', fontsize=9, fontweight='bold', color='red')
            elif '(FK)' in field:
                ax.text(x, field_y, field, ha='center', va='center', fontsize=9, color='blue')
            else:
                ax.text(x, field_y, field, ha='center', va='center', fontsize=9)
            field_y -= 0.25
    
    # Relationships
    relationships = [
        (4, 8, 7, 8, '1:M'),      # Users -> Products
        (3, 6.5, 3, 6.2, '1:M'),  # Users -> Reviews
        (4, 5, 7, 5, '1:M'),      # Reviews -> Predictions
        (8, 6.5, 8, 6.2, '1:1'),  # Products -> Reviews
        (5.5, 6.5, 5.5, 3.2, '1:M'), # Users -> Logs
        (9, 5, 10, 5, '1:M'),     # Predictions -> Models
    ]
    
    for x1, y1, x2, y2, label in relationships:
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=2)
        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mid_x, mid_y + 0.1, label, ha='center', va='center', fontsize=9,
               bbox=dict(boxstyle="round,pad=0.2", facecolor='lightgreen', alpha=0.8))
    
    ax.set_title('Fig 4.7 - ER Diagram (Database Schema)\nData Model Relationships', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_4_7_er_diagram.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_activity_diagram():
    """Figure 4.5 - Activity Diagram"""
    fig, ax = plt.subplots(figsize=(10, 14))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 16)
    ax.axis('off')
    
    # Start node
    start_circle = Circle((4, 15), 0.2, facecolor='black', edgecolor='black')
    ax.add_patch(start_circle)
    
    # Activity nodes (rounded rectangles)
    activities = [
        (4, 14, 'User enters\nProduct URL'),
        (4, 12.5, 'Validate URL\nformat'),
        (4, 11, 'Extract ASIN\nfrom URL'),
        (4, 9.5, 'Check cache for\nexisting results'),
        (4, 8, 'Scrape product\nreviews'),
        (4, 6.5, 'Preprocess\nreview text'),
        (4, 5, 'Extract features\n(TF-IDF, BERT)'),
        (4, 3.5, 'Apply ML model\nfor prediction'),
        (4, 2, 'Generate analysis\nreport'),
        (4, 0.5, 'Display results\nto user')
    ]
    
    for x, y, label in activities:
        activity_rect = FancyBboxPatch((x-1, y-0.4), 2, 0.8, boxstyle="round,pad=0.1", 
                                      facecolor='lightblue', edgecolor='blue', linewidth=2)
        ax.add_patch(activity_rect)
        ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Decision diamonds
    decisions = [
        (4, 13, 'Valid URL?'),
        (4, 10, 'Cache hit?'),
        (4, 7, 'Reviews found?')
    ]
    
    for x, y, label in decisions:
        # Diamond shape using rotated square
        diamond = FancyBboxPatch((x-0.8, y-0.3), 1.6, 0.6, boxstyle="round,pad=0.05", 
                                facecolor='yellow', edgecolor='orange', linewidth=2)
        ax.add_patch(diamond)
        ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
    
    # Flow arrows
    flows = [
        (4, 14.8, 4, 14.4),    # Start to first activity
        (4, 13.6, 4, 13.3),    # First activity to decision
        (4, 12.7, 4, 12.9),    # Decision to validate
        (4, 12.1, 4, 11.4),    # Validate to extract
        (4, 10.6, 4, 10.3),    # Extract to cache decision
        (4, 9.7, 4, 9.9),     # Cache decision result
        (4, 9.1, 4, 8.4),     # To scraping
        (4, 7.6, 4, 7.3),     # Scraping to decision
        (4, 6.7, 4, 6.9),     # Decision result
        (4, 6.1, 4, 5.4),     # To preprocessing
        (4, 4.6, 4, 3.9),     # To feature extraction
        (4, 3.1, 4, 2.4),     # To ML model
        (4, 1.6, 4, 0.9),     # To results
    ]
    
    for x1, y1, x2, y2 in flows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='->', color='black', lw=2))
    
    # Error paths
    error_paths = [
        (5, 13, 6.5, 13, 'No'),
        (5, 10, 6.5, 10, 'Yes'),
        (5, 7, 6.5, 7, 'No')
    ]
    
    for x1, y1, x2, y2, label in error_paths:
        ax.plot([x1, x2], [y1, y2], 'r--', linewidth=2)
        ax.text((x1+x2)/2, y1+0.2, label, ha='center', va='center', fontsize=9, color='red')
    
    # Error handling boxes
    error_boxes = [
        (6.5, 13, 'Show error\nmessage'),
        (6.5, 10, 'Return cached\nresults'),
        (6.5, 7, 'Show no reviews\nfound message')
    ]
    
    for x, y, label in error_boxes:
        error_rect = FancyBboxPatch((x-0.7, y-0.3), 1.4, 0.6, boxstyle="round,pad=0.05", 
                                   facecolor='lightcoral', edgecolor='red', linewidth=2)
        ax.add_patch(error_rect)
        ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
    
    # End node
    end_circle = Circle((4, 0), 0.2, facecolor='black', edgecolor='black')
    ax.add_patch(end_circle)
    end_inner = Circle((4, 0), 0.1, facecolor='white', edgecolor='white')
    ax.add_patch(end_inner)
    
    ax.set_title('Fig 4.5 - Activity Diagram\nAnalysis Workflow Process', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_4_5_activity_diagram.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    print("🎨 Creating Figure 4.2 - DFD Level 0...")
    create_dfd_level_0()
    
    print("🎨 Creating Figure 4.4 - Use Case Diagram...")
    create_use_case_diagram()
    
    print("🎨 Creating Figure 4.5 - Activity Diagram...")
    create_activity_diagram()
    
    print("🎨 Creating Figure 4.6 - Class Diagram...")
    create_class_diagram()
    
    print("🎨 Creating Figure 4.7 - ER Diagram...")
    create_er_diagram()
    
    print("✅ All UML and system design diagrams created!")
    print("📂 Check docs/figures/diagrams/ for all generated diagrams")