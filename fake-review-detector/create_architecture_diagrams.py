import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

# Create directory for diagrams
import os
os.makedirs('docs/figures/diagrams', exist_ok=True)

# Figure 4.1 - System Architecture Diagram
def create_system_architecture():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # Define colors
    frontend_color = '#E3F2FD'
    backend_color = '#FFF3E0'
    ml_color = '#E8F5E8'
    data_color = '#FCE4EC'
    
    # Frontend Layer
    frontend_box = FancyBboxPatch((0.5, 6.5), 9, 1, boxstyle="round,pad=0.1", 
                                 facecolor=frontend_color, edgecolor='#1976D2', linewidth=2)
    ax.add_patch(frontend_box)
    ax.text(5, 7, 'FRONTEND LAYER\n(HTML/CSS/JavaScript)', ha='center', va='center', 
           fontsize=12, fontweight='bold', color='#1976D2')
    
    # API Gateway
    api_box = FancyBboxPatch((4, 5.5), 2, 0.7, boxstyle="round,pad=0.05", 
                            facecolor='#FFEB3B', edgecolor='#F57F17', linewidth=2)
    ax.add_patch(api_box)
    ax.text(5, 5.85, 'Flask API\nGateway', ha='center', va='center', 
           fontsize=10, fontweight='bold')
    
    # Backend Services
    backend_box = FancyBboxPatch((0.5, 3.5), 9, 1.5, boxstyle="round,pad=0.1", 
                                facecolor=backend_color, edgecolor='#F57C00', linewidth=2)
    ax.add_patch(backend_box)
    ax.text(5, 4.7, 'BACKEND SERVICES LAYER', ha='center', va='center', 
           fontsize=12, fontweight='bold', color='#F57C00')
    
    # Individual backend components
    components = [
        (1.5, 4, 'Web Scraper'),
        (3.5, 4, 'Preprocessor'),
        (5.5, 4, 'Review Analyzer'),
        (7.5, 4, 'Response Handler')
    ]
    
    for x, y, label in components:
        comp_box = Rectangle((x-0.4, y-0.2), 0.8, 0.4, facecolor='white', 
                           edgecolor='#F57C00', linewidth=1)
        ax.add_patch(comp_box)
        ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
    
    # ML Model Layer
    ml_box = FancyBboxPatch((2, 2), 6, 1, boxstyle="round,pad=0.1", 
                           facecolor=ml_color, edgecolor='#388E3C', linewidth=2)
    ax.add_patch(ml_box)
    ax.text(5, 2.5, 'MACHINE LEARNING LAYER\n(BERT + Ensemble Models)', ha='center', va='center', 
           fontsize=12, fontweight='bold', color='#388E3C')
    
    # Data Layer
    data_box = FancyBboxPatch((0.5, 0.5), 9, 1, boxstyle="round,pad=0.1", 
                             facecolor=data_color, edgecolor='#C2185B', linewidth=2)
    ax.add_patch(data_box)
    ax.text(5, 1, 'DATA LAYER\n(Cached Results + Training Data)', ha='center', va='center', 
           fontsize=12, fontweight='bold', color='#C2185B')
    
    # Add arrows
    arrows = [
        (5, 6.4, 5, 6.3),  # Frontend to API
        (5, 5.4, 5, 5.1),  # API to Backend
        (5, 3.4, 5, 3.1),  # Backend to ML
        (5, 1.9, 5, 1.6)   # ML to Data
    ]
    
    for x1, y1, x2, y2 in arrows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='<->', color='red', lw=2))
    
    ax.set_title('Fig 4.1 - System Architecture Diagram\nFake Review Detector System', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_4_1_system_architecture.png', dpi=300, bbox_inches='tight')
    plt.show()

# Figure 5.1 - Project Workflow
def create_project_workflow():
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis('off')
    
    # Workflow steps
    steps = [
        (1, 4.5, 'Data\nCollection'),
        (3, 4.5, 'Data\nPreprocessing'),
        (5, 4.5, 'Feature\nExtraction'),
        (7, 4.5, 'Model\nTraining'),
        (9, 4.5, 'Model\nEvaluation'),
        (11, 4.5, 'Deployment')
    ]
    
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    for i, (x, y, label) in enumerate(steps):
        # Create rounded rectangle
        box = FancyBboxPatch((x-0.6, y-0.4), 1.2, 0.8, boxstyle="round,pad=0.1", 
                            facecolor=colors[i], edgecolor='black', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Add arrows between steps
        if i < len(steps) - 1:
            ax.annotate('', xy=(steps[i+1][0]-0.6, y), xytext=(x+0.6, y),
                       arrowprops=dict(arrowstyle='->', color='blue', lw=2))
    
    # Add sub-processes
    sub_processes = [
        (1, 3, 'Amazon\nScraping'),
        (3, 3, 'Text\nCleaning'),
        (5, 3, 'TF-IDF\nBERT'),
        (7, 3, 'Ensemble\nLearning'),
        (9, 3, 'Cross\nValidation'),
        (11, 3, 'Flask\nAPI')
    ]
    
    for i, (x, y, label) in enumerate(sub_processes):
        ax.text(x, y, label, ha='center', va='center', fontsize=9, 
               bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgray', alpha=0.7))
        
        # Connect to main process
        ax.plot([x, x], [y+0.3, 4.1], 'k--', alpha=0.5)
    
    ax.set_title('Fig 5.1 - Project Workflow\nEnd-to-End Development Process', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_5_1_project_workflow.png', dpi=300, bbox_inches='tight')
    plt.show()

# Figure 5.2 - Feature Extraction Pipeline
def create_feature_pipeline():
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4)
    ax.axis('off')
    
    # Pipeline stages
    stages = [
        (1, 2, 'Raw Review\nText'),
        (3, 2, 'Text\nCleaning'),
        (5, 2, 'Tokenization'),
        (7, 2, 'TF-IDF\nVectorization'),
        (9, 2, 'BERT\nEmbeddings'),
        (11, 2, 'Feature\nCombination'),
        (13, 2, 'ML Model\nInput')
    ]
    
    # Colors for each stage
    stage_colors = ['#FFE5E5', '#E5F3FF', '#E5FFE5', '#FFF5E5', '#F0E5FF', '#FFE5F0', '#E5FFFF']
    
    for i, (x, y, label) in enumerate(stages):
        # Create boxes
        box = FancyBboxPatch((x-0.7, y-0.5), 1.4, 1, boxstyle="round,pad=0.1", 
                            facecolor=stage_colors[i], edgecolor='black', linewidth=1.5)
        ax.add_patch(box)
        ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Add arrows
        if i < len(stages) - 1:
            ax.annotate('', xy=(stages[i+1][0]-0.7, y), xytext=(x+0.7, y),
                       arrowprops=dict(arrowstyle='->', color='blue', lw=2))
    
    # Add examples below each stage
    examples = [
        'This product is\namazing! Love it!',
        'product amazing\nlove',
        '["product", "amazing",\n"love"]',
        '[0.2, 0.8, 0.1,\n..., 0.3]',
        '[0.742, -0.123,\n..., 0.891]',
        'Combined Vector\n[1024 features]',
        'Prediction:\nGenuine/Fake'
    ]
    
    for i, (x, y, label) in enumerate(stages):
        ax.text(x, 0.8, examples[i], ha='center', va='center', fontsize=8, 
               bbox=dict(boxstyle="round,pad=0.2", facecolor='lightyellow', alpha=0.8))
    
    ax.set_title('Fig 5.2 - Feature Extraction Pipeline\nText Processing to Model Input', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_5_2_feature_pipeline.png', dpi=300, bbox_inches='tight')
    plt.show()

# Figure 6.7 - Deployment Architecture
def create_deployment_architecture():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # User
    user_box = FancyBboxPatch((1, 6.5), 2, 1, boxstyle="round,pad=0.1", 
                             facecolor='#E1F5FE', edgecolor='#0277BD', linewidth=2)
    ax.add_patch(user_box)
    ax.text(2, 7, 'User\nBrowser', ha='center', va='center', fontsize=11, fontweight='bold')
    
    # Web Server
    web_box = FancyBboxPatch((7, 6.5), 2, 1, boxstyle="round,pad=0.1", 
                            facecolor='#F3E5F5', edgecolor='#7B1FA2', linewidth=2)
    ax.add_patch(web_box)
    ax.text(8, 7, 'Flask\nWeb Server', ha='center', va='center', fontsize=11, fontweight='bold')
    
    # Application Layer
    app_box = FancyBboxPatch((4, 4.5), 2, 1.5, boxstyle="round,pad=0.1", 
                            facecolor='#E8F5E8', edgecolor='#388E3C', linewidth=2)
    ax.add_patch(app_box)
    ax.text(5, 5.25, 'Application\nLayer\n(Python)', ha='center', va='center', 
           fontsize=11, fontweight='bold')
    
    # ML Models
    ml_box = FancyBboxPatch((1, 2.5), 3, 1.5, boxstyle="round,pad=0.1", 
                           facecolor='#FFF3E0', edgecolor='#F57C00', linewidth=2)
    ax.add_patch(ml_box)
    ax.text(2.5, 3.25, 'ML Models\n(BERT + Ensemble)', ha='center', va='center', 
           fontsize=11, fontweight='bold')
    
    # Cache Layer
    cache_box = FancyBboxPatch((6, 2.5), 3, 1.5, boxstyle="round,pad=0.1", 
                              facecolor='#FCE4EC', edgecolor='#C2185B', linewidth=2)
    ax.add_patch(cache_box)
    ax.text(7.5, 3.25, 'Cache Layer\n(JSON Files)', ha='center', va='center', 
           fontsize=11, fontweight='bold')
    
    # External APIs
    api_box = FancyBboxPatch((4, 0.5), 2, 1, boxstyle="round,pad=0.1", 
                            facecolor='#FFEBEE', edgecolor='#D32F2F', linewidth=2)
    ax.add_patch(api_box)
    ax.text(5, 1, 'External APIs\n(Amazon)', ha='center', va='center', 
           fontsize=11, fontweight='bold')
    
    # Add connection arrows
    connections = [
        (3, 7, 7, 7),      # User to Web Server
        (8, 6.5, 5.5, 5.8), # Web Server to App
        (4.5, 4.5, 3, 4),  # App to ML Models
        (5.5, 4.5, 7, 4),  # App to Cache
        (5, 4.5, 5, 1.5)   # App to External APIs
    ]
    
    for x1, y1, x2, y2 in connections:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='<->', color='red', lw=2))
    
    # Add labels for connections
    ax.text(5, 7.3, 'HTTP\nRequests', ha='center', va='center', fontsize=9, 
           bbox=dict(boxstyle="round,pad=0.2", facecolor='yellow', alpha=0.7))
    ax.text(3.8, 3.8, 'Model\nInference', ha='center', va='center', fontsize=9, 
           bbox=dict(boxstyle="round,pad=0.2", facecolor='yellow', alpha=0.7))
    
    ax.set_title('Fig 6.7 - Deployment Architecture\nSystem Component Interaction', 
                fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('docs/figures/diagrams/fig_6_7_deployment_architecture.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    print("🎨 Creating Figure 4.1 - System Architecture...")
    create_system_architecture()
    
    print("🎨 Creating Figure 5.1 - Project Workflow...")
    create_project_workflow()
    
    print("🎨 Creating Figure 5.2 - Feature Extraction Pipeline...")
    create_feature_pipeline()
    
    print("🎨 Creating Figure 6.7 - Deployment Architecture...")
    create_deployment_architecture()
    
    print("✅ All architectural diagrams created in docs/figures/diagrams/")