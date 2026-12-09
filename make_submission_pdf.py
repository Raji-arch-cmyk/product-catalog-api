from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem, KeepTogether, PageBreak
from datetime import datetime

out = 'Lab2_Postman_Report_and_Responsible_AI_Reflection.pdf'
doc = SimpleDocTemplate(out, pagesize=letter, leftMargin=0.6*inch, rightMargin=0.6*inch, topMargin=0.6*inch, bottomMargin=0.5*inch)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='CenterTitle', parent=styles['Title'], alignment=TA_CENTER, fontSize=16, leading=20, spaceAfter=12))
styles.add(ParagraphStyle(name='CenterSub', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10, leading=12, textColor=colors.HexColor('#333333'), spaceAfter=12))
styles.add(ParagraphStyle(name='Justify', parent=styles['Normal'], alignment=TA_JUSTIFY, fontSize=9.5, leading=12, spaceAfter=6))
styles.add(ParagraphStyle(name='Small', parent=styles['Normal'], fontSize=9, leading=11, spaceAfter=4))
styles.add(ParagraphStyle(name='SmallCenter', parent=styles['Normal'], fontSize=9, leading=11, alignment=TA_CENTER, textColor=colors.HexColor('#444444')))
styles.add(ParagraphStyle(name='Cell', parent=styles['Normal'], fontSize=8.2, leading=10))
styles.add(ParagraphStyle(name='CellHeader', parent=styles['Normal'], fontSize=8.5, leading=10, textColor=colors.white, fontName='Helvetica-Bold'))

story = []
story.append(Paragraph('Laboratory Exercise 2 — Product Catalog API + AI', styles['CenterTitle']))
story.append(Paragraph('Postman Testing Report and Responsible AI Reflection<br/>Generated: ' + datetime.now().strftime('%Y-%m-%d %H:%M'), styles['CenterSub']))

story.append(Paragraph('<b>Important note (honesty/transparency)</b>', styles['Heading3']))
story.append(Paragraph('This PDF was prepared in a local coding environment. I verified the API behavior using Flask\'s test client (automated local requests) and created an importable Postman collection with <font name="Courier">pm.test</font> scripts. I did <b>not</b> capture live Postman GUI screenshots in this environment and I have not fabricated screenshots. The "Actual Result / Screenshot" column below includes placeholders where you should paste your own Postman screenshots after running the collection.', styles['Justify']))

story.append(Paragraph('<b>How to run and capture screenshots</b>', styles['Heading3']))
steps = [
    'Activate venv and start API: <font name="Courier">source venv/bin/activate &amp;&amp; python app.py</font> (runs at http://127.0.0.1:5000).',
    'In Postman, import <font name="Courier">Lab2_ProductCatalog_AI.postman_collection.json</font>.',
    'Confirm collection variable <font name="Courier">baseUrl</font> is http://127.0.0.1:5000. Run requests 1-8 in order (Collection Runner recommended).',
    'For each request, capture a screenshot showing method+URL, request body/params, response status, and response body. Paste screenshots into the placeholders in this report (or attach separately).',
    'Model note: the included <font name="Courier">category_model.joblib</font> (trained on 40 rows) produces low confidence for vague inputs (e.g., "Generic product item for daily use" => Electronics, ~0.28, needs_review true). I did not observe a natural >=0.60 confidence from the current small model during local checks; request #4 includes a strong clothing description but may still be <0.60. Do not mark #4 as passed unless your run shows confidence >= 0.60 and needs_review false. To find a suitable input for the current model, run: <font name="Courier">./venv/bin/python -c "import joblib; m=joblib.load(\'category_model.joblib\'); s=\'men\\\'s cotton t-shirt casual wear breathable fabric clothing jeans jacket\'; p=m.predict([s])[0]; pr=m.predict_proba([s])[0]; print(p, max(pr))"</font> and try stronger domain-specific wording; or retrain with more/balanced data and re-test honestly.'
]
story.append(ListFlowable([ListItem(Paragraph(s, styles['Small']), leftIndent=10) for s in steps], bulletType='1', leftIndent=6))

story.append(Spacer(1, 0.05*inch))
story.append(Paragraph('<b>Postman Test Cases (8)</b>', styles['Heading3']))

# table
header = ['# / Request', 'Expected', 'Actual (local test client) / Screenshot placeholder']
rows = [
    ['1. POST /api/products (with category)', '201; category="Furniture"; category_source="user"; no category_confidence/needs_review', 'LOCAL: 201. Body included category="Furniture", category_source="user"; no confidence/needs_review. [Paste Postman screenshot here]'],
    ['2. POST /api/products (no category)', '201; category_source="ai"; category, category_confidence, needs_review present', 'LOCAL: 201. category="Electronics", category_source="ai", category_confidence=0.39, needs_review=true for "Wireless gaming headset..." (AI predicted). [Paste Postman screenshot here]'],
    ['3. POST /api/products (low confidence <0.60)', '201; category_source="ai"; confidence < 0.60; needs_review=true; response includes confirmation message', 'LOCAL: 201. "Generic product item for daily use" => category="Electronics", confidence=0.28, needs_review=true, message asks to confirm predicted category. [Paste Postman screenshot here]'],
    ['4. POST /api/products (confidence >=0.60)', '201; category_source="ai"; confidence >= 0.60; needs_review=false; no confirmation message', 'LOCAL: NOT CONFIRMED with current small model. Candidate input gave <0.60 in local check. Run and capture actual result; only mark pass if confidence >=0.60. [Paste Postman screenshot here]'],
    ['5. GET /api/products', '200; JSON array of products; includes saved AI/user category fields', 'LOCAL: 200; returned array (length grew as products created). [Paste Postman screenshot here]'],
    ['6. GET /api/products/{id}', '200; product object with expected fields including category_source', 'LOCAL: 200 for created user product; returned id/name/price/category_source="user". [Paste Postman screenshot here]'],
    ['7. GET /api/products/{id}/similar (existing)', '200; body has product_id and similar_products array; length <= 3; items include id/name/description/category', 'LOCAL: 200 for id=1; similar_products length 3 (<=3), items included id/name/description/similarity_score. [Paste Postman screenshot here]'],
    ['8. GET /api/products/99999/similar (nonexistent)', '404; JSON error with status/message/product_id', 'LOCAL: 404; {"status":"error","message":"Product not found.","product_id":99999}. [Paste Postman screenshot here]'],
]

table_data = [[Paragraph(header[0], styles['CellHeader']), Paragraph(header[1], styles['CellHeader']), Paragraph(header[2], styles['CellHeader'])]]
for r in rows:
    table_data.append([Paragraph(r[0], styles['Cell']), Paragraph(r[1], styles['Cell']), Paragraph(r[2], styles['Cell'])])

table = Table(table_data, colWidths=[1.7*inch, 2.2*inch, 3.2*inch], repeatRows=1)
table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1f4e79')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f3f6fa')]),
    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,-1), 8),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#999999')),
    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#666666')),
    ('PADDING', (0,0), (-1,-1), 4),
]))
story.append(table)

story.append(Spacer(1, 0.15*inch))
story.append(Paragraph('<b>Responsible AI Reflection (one page)</b>', styles['Heading3']))

reflection = [
    ('What the AI feature can get wrong', 
     'The category classifier can predict the wrong category, especially for short, vague, or ambiguous descriptions (e.g., "Generic product item for daily use" was predicted as Electronics with low confidence). It can also be overconfident or inconsistent on inputs outside the training distribution. The similar-products feature can return items that share words but are not truly substitutes (lexical similarity is not the same as meaning), and it may return no useful matches when descriptions are missing or sparse.'),
    ('Possible bias or gaps in the training dataset',
     'The dataset is very small (40 rows, 10 per class) and covers only four categories (Electronics, Food, Clothing, School Supplies). It lacks real product diversity, brands, multilingual/Filipino terms, typos, slang, and edge cases. This creates gaps: products like furniture, medicine, or tools have no correct class. The class balance in the sample is clean but unrealistic; real catalogs are imbalanced. Because of the small dataset, measured confidence/probability can be misleadingly low or unstable and should not be treated as a calibrated certainty.'),
    ('How users can correct an AI-predicted category',
     'The API allows the client to supply a <font name="Courier">category</font> when creating/updating a product; a user-provided category is stored as <font name="Courier">category_source="user"</font> and is never overwritten by the model. When AI confidence is below 0.60, the API sets <font name="Courier">needs_review=true</font> and returns a message asking the user to confirm the predicted category. In a full UI/workflow, flagged items should be shown in a review queue where a human can accept or correct the label before publishing.'),
    ('What kinds of data should never be sent to an external AI service',
     'Do not send secrets or sensitive personal data: passwords, API keys, tokens, payment/card numbers, government IDs, health/medical records, precise home addresses, private messages, or any data covered by privacy/security policy. Product descriptions may also contain confidential business information (unreleased products, supplier contracts, internal pricing). For this lab the model runs locally; if moved to an external AI service, data minimization, redaction, consent, and a data-processing review would be required.')
]

for title, body in reflection:
    story.append(Paragraph(f'<b>{title}.</b> {body}', styles['Justify']))

story.append(Spacer(1, 0.1*inch))
story.append(Paragraph('<i>End of report.</i>', styles['SmallCenter']))

doc.build(story)
print('wrote', out)
