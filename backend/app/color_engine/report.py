from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from typing import Dict, Any
from .analyzer import AnalysisMetrics
from .scoring import RecommendationOutput

def generate_pdf_report(metrics: AnalysisMetrics, recommendations: RecommendationOutput) -> bytes:
    buffer = BytesIO()
    
    # Page setup
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=30,
        textColor=colors.HexColor("#1A202C"),
        alignment=0,
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#2D3748"),
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=8
    )
    
    label_style = ParagraphStyle(
        'DocLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        textColor=colors.HexColor("#2D3748")
    )
    
    value_style = ParagraphStyle(
        'DocValue',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=12,
        textColor=colors.HexColor("#718096")
    )
    
    table_text_style = ParagraphStyle(
        'TableText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#2D3748")
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#FFFFFF")
    )
    
    # --- HEADER ---
    story.append(Paragraph("CHROMATICAI PERSONAL COLOR ANALYSIS", title_style))
    story.append(Paragraph("A scientific color analysis report based on computer vision, skin photometry, and seasonal color theory.", body_style))
    story.append(Spacer(1, 10))
    
    # --- SECTION 1: PERSONAL COLOR PROFILE ---
    story.append(Paragraph("Your Natural Color Profile", h2_style))
    
    # Table showing Skin, Hair, Eye Swatches
    # Let's create swatches using empty cells and background color styles
    swatch_data = [
        [
            Paragraph("Skin Color", label_style), 
            "", # Swatch
            Paragraph(f"HEX: {metrics.skin_hex}<br/>LAB: ({metrics.skin_lab[0]:.1f}, {metrics.skin_lab[1]:.1f}, {metrics.skin_lab[2]:.1f})", value_style)
        ],
        [
            Paragraph("Hair Color", label_style), 
            "", # Swatch
            Paragraph(f"HEX: {metrics.hair_hex}<br/>LAB: ({metrics.hair_lab[0]:.1f}, {metrics.hair_lab[1]:.1f}, {metrics.hair_lab[2]:.1f})", value_style)
        ],
        [
            Paragraph("Eye Color", label_style), 
            "", # Swatch
            Paragraph(f"HEX: {metrics.eye_hex}<br/>LAB: ({metrics.eye_lab[0]:.1f}, {metrics.eye_lab[1]:.1f}, {metrics.eye_lab[2]:.1f})", value_style)
        ],
    ]
    
    swatch_table = Table(swatch_data, colWidths=[100, 80, 360])
    swatch_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        # Skin swatch
        ('BACKGROUND', (1, 0), (1, 0), colors.HexColor(metrics.skin_hex)),
        # Hair swatch
        ('BACKGROUND', (1, 1), (1, 1), colors.HexColor(metrics.hair_hex)),
        # Eye swatch
        ('BACKGROUND', (1, 2), (1, 2), colors.HexColor(metrics.eye_hex)),
    ]))
    
    story.append(swatch_table)
    story.append(Spacer(1, 15))
    
    # --- SECTION 2: SEASONAL CLASSIFICATION ---
    story.append(Paragraph("Seasonal Color Classification", h2_style))
    season_text = (
        f"<b>Dominant Season:</b> {metrics.season_4} <br/>"
        f"<b>Flow Season (12-Season System):</b> {metrics.season_12} <br/><br/>"
        f"<b>Scientific Analysis:</b> {metrics.explanation}"
    )
    story.append(Paragraph(season_text, body_style))
    story.append(Spacer(1, 15))
    
    # --- SECTION 3: TOP 5 RECOMMENDATIONS ---
    story.append(Paragraph("Top 5 Clothing Color Recommendations", h2_style))
    
    rec_table_data = [
        [
            Paragraph("Rank", table_header_style),
            Paragraph("Color Swatch", table_header_style),
            Paragraph("Color Details", table_header_style),
            Paragraph("Scientific Recommendation Rationale", table_header_style)
        ]
    ]
    
    table_styles = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2D3748")),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]
    
    for i, sc in enumerate(recommendations.top_5):
        row_idx = i + 1
        color_details = f"<b>{sc.color.name}</b><br/>HEX: {sc.color.hex_code}<br/>Score: {sc.score}/100"
        
        # Reasons list formatted as HTML
        reasons_html = " • " + "<br/> • ".join(sc.reasons)
        
        rec_table_data.append([
            Paragraph(f"#{row_idx}", table_text_style),
            "", # Swatch cell
            Paragraph(color_details, table_text_style),
            Paragraph(reasons_html, table_text_style)
        ])
        
        # Color the swatch cell
        table_styles.append(('BACKGROUND', (1, row_idx), (1, row_idx), colors.HexColor(sc.color.hex_code)))
        
    rec_table = Table(rec_table_data, colWidths=[40, 80, 140, 280])
    rec_table.setStyle(TableStyle(table_styles))
    story.append(rec_table)
    story.append(Spacer(1, 15))
    
    # --- SECTION 4: PALETTE SUMMARY ---
    story.append(Paragraph("Palette Summary Matrix", h2_style))
    
    # Grid of Neutrals and Colors to Avoid
    summary_data = [
        [
            Paragraph("Best Neutrals", table_header_style),
            Paragraph("Colors to Avoid", table_header_style)
        ]
    ]
    
    # Let's put top 4 neutrals and top 4 avoids side by side
    neutral_list = [sc.color.name for sc in recommendations.neutrals[:5]]
    avoid_list = [sc.color.name for sc in recommendations.avoid[:5]]
    
    row_count = max(len(neutral_list), len(avoid_list))
    summary_table_styles = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4A5568")),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]
    
    for r in range(row_count):
        row_idx = r + 1
        n_name = neutral_list[r] if r < len(neutral_list) else ""
        n_hex = recommendations.neutrals[r].color.hex_code if r < len(neutral_list) else ""
        
        a_name = avoid_list[r] if r < len(avoid_list) else ""
        a_hex = recommendations.avoid[r].color.hex_code if r < len(avoid_list) else ""
        
        n_text = f"<b>{n_name}</b> ({n_hex})" if n_name else ""
        a_text = f"<b>{a_name}</b> ({a_hex})" if a_name else ""
        
        summary_data.append([
            Paragraph(n_text, table_text_style),
            Paragraph(a_text, table_text_style)
        ])
        
        if n_hex:
            # We can't color just a text background, but we can put a small marker. 
            # To keep report lab rendering simple, we can color the text background or leave it plain.
            # Table cell colors are easiest, let's keep it simple with clean text.
            pass
            
    summary_table = Table(summary_data, colWidths=[270, 270])
    summary_table.setStyle(TableStyle(summary_table_styles))
    story.append(summary_table)
    
    # Build Document
    doc.build(story)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
