# backend/survey/export.py
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.shared import OxmlElement, qn
import os
from datetime import datetime


def create_workflow_docx(workflow, output_path):
    """
    Create a Word document from workflow data.
    
    Args:
        workflow: Workflow instance
        output_path: Path where the .docx file will be saved
    """
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Malgun Gothic'  # Korean font
    font.size = Pt(11)
    
    # Create custom styles
    _create_custom_styles(doc)
    
    # Add title page
    _add_title_page(doc, workflow)
    
    # Add page break
    doc.add_page_break()
    
    # Add table of contents placeholder
    _add_toc_placeholder(doc, workflow)
    
    # Add page break
    doc.add_page_break()
    
    # Add workflow overview
    _add_workflow_overview(doc, workflow)
    
    # Add questions section
    _add_questions_section(doc, workflow)
    
    # Add flow diagram section
    _add_flow_diagram_section(doc, workflow)
    
    # Add appendix
    _add_appendix(doc, workflow)
    
    # Save document
    doc.save(output_path)
    return output_path


def _create_custom_styles(doc):
    """Create custom paragraph styles"""
    styles = doc.styles
    
    # Heading 1 style
    try:
        heading1 = styles['Heading 1']
    except KeyError:
        heading1 = styles.add_style('Heading 1', WD_STYLE_TYPE.PARAGRAPH)
    
    heading1.font.name = 'Malgun Gothic'
    heading1.font.size = Pt(16)
    heading1.font.bold = True
    
    # Heading 2 style
    try:
        heading2 = styles['Heading 2']
    except KeyError:
        heading2 = styles.add_style('Heading 2', WD_STYLE_TYPE.PARAGRAPH)
    
    heading2.font.name = 'Malgun Gothic'
    heading2.font.size = Pt(14)
    heading2.font.bold = True
    
    # Question style
    question_style = styles.add_style('Question', WD_STYLE_TYPE.PARAGRAPH)
    question_style.font.name = 'Malgun Gothic'
    question_style.font.size = Pt(12)
    question_style.font.bold = True
    
    # Option style
    option_style = styles.add_style('Option', WD_STYLE_TYPE.PARAGRAPH)
    option_style.font.name = 'Malgun Gothic'
    option_style.font.size = Pt(11)


def _add_title_page(doc, workflow):
    """Add title page"""
    # Main title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run(workflow.title)
    title_run.font.size = Pt(24)
    title_run.font.bold = True
    title_run.font.name = 'Malgun Gothic'
    
    doc.add_paragraph()  # Empty line
    
    # Subtitle
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run('설문조사 설계 문서')
    subtitle_run.font.size = Pt(16)
    subtitle_run.font.name = 'Malgun Gothic'
    
    # Add multiple empty lines
    for _ in range(10):
        doc.add_paragraph()
    
    # Document info
    info_table = doc.add_table(rows=5, cols=2)
    info_table.style = 'Table Grid'
    
    info_data = [
        ('문서명', workflow.title),
        ('설명', workflow.description or ''),
        ('작성자', workflow.owner.username),
        ('생성일', workflow.created_at.strftime('%Y년 %m월 %d일')),
        ('버전', f'v{workflow.version}')
    ]
    
    for i, (label, value) in enumerate(info_data):
        row_cells = info_table.rows[i].cells
        row_cells[0].text = label
        row_cells[1].text = str(value)
        
        # Set cell formatting
        for cell in row_cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = 'Malgun Gothic'
                    run.font.size = Pt(11)


def _add_toc_placeholder(doc, workflow):
    """Add table of contents placeholder"""
    doc.add_heading('목차', level=1)
    
    nodes = workflow.get_nodes()
    
    toc_items = [
        '1. 워크플로우 개요',
        '2. 질문 목록',
    ]
    
    # Add questions to TOC
    for i, node in enumerate(nodes, 1):
        toc_items.append(f'  2.{i}. {node.get("title", f"질문 {i}")}')
    
    toc_items.extend([
        '3. 분기 흐름도',
        '4. 부록',
        '  4.1. 옵션별 이동 경로',
        '  4.2. 검증 규칙'
    ])
    
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.style = 'Normal'


def _add_workflow_overview(doc, workflow):
    """Add workflow overview section"""
    doc.add_heading('1. 워크플로우 개요', level=1)
    
    # Basic info
    doc.add_heading('1.1. 기본 정보', level=2)
    
    overview_table = doc.add_table(rows=6, cols=2)
    overview_table.style = 'Table Grid'
    
    nodes = workflow.get_nodes()
    edges = workflow.get_edges()
    
    overview_data = [
        ('워크플로우 ID', str(workflow.id)),
        ('제목', workflow.title),
        ('설명', workflow.description or 'N/A'),
        ('총 질문 수', str(len(nodes))),
        ('총 연결 수', str(len(edges))),
        ('마지막 수정일', workflow.updated_at.strftime('%Y년 %m월 %d일 %H:%M'))
    ]
    
    for i, (label, value) in enumerate(overview_data):
        row_cells = overview_table.rows[i].cells
        row_cells[0].text = label
        row_cells[1].text = value
    
    doc.add_paragraph()
    
    # Workflow statistics
    doc.add_heading('1.2. 통계', level=2)
    
    mcq_count = sum(1 for node in nodes if node.get('type') == 'mcq')
    open_count = sum(1 for node in nodes if node.get('type') == 'open')
    
    stats_data = [
        f'• 객관식 질문: {mcq_count}개',
        f'• 주관식 질문: {open_count}개',
        f'• 총 선택지 수: {sum(len(node.get("options", [])) for node in nodes)}개',
        f'• 종료 옵션 수: {sum(1 for node in nodes for opt in node.get("options", []) if opt.get("stop"))}개'
    ]
    
    for stat in stats_data:
        doc.add_paragraph(stat)


def _add_questions_section(doc, workflow):
    """Add detailed questions section"""
    doc.add_heading('2. 질문 목록', level=1)
    
    nodes = workflow.get_nodes()
    
    for i, node in enumerate(nodes, 1):
        # Question header
        question_heading = f'2.{i}. {node.get("title", f"질문 {i}")}'
        doc.add_heading(question_heading, level=2)
        
        # Question details table
        q_table = doc.add_table(rows=4, cols=2)
        q_table.style = 'Table Grid'
        
        q_data = [
            ('노드 ID', node.get('id', '')),
            ('질문 유형', '객관식' if node.get('type') == 'mcq' else '주관식'),
            ('질문 텍스트', node.get('question_text', '')),
            ('위치', f"X: {node.get('meta', {}).get('x', 0)}, Y: {node.get('meta', {}).get('y', 0)}")
        ]
        
        for j, (label, value) in enumerate(q_data):
            row_cells = q_table.rows[j].cells
            row_cells[0].text = label
            row_cells[1].text = str(value)
        
        # Add options if MCQ
        options = node.get('options', [])
        if options:
            doc.add_paragraph()
            doc.add_paragraph('선택지:', style='Question')
            
            option_table = doc.add_table(rows=len(options) + 1, cols=4)
            option_table.style = 'Table Grid'
            
            # Header row
            header_cells = option_table.rows[0].cells
            headers = ['번호', '선택지', '다음 이동', '종료 여부']
            for k, header in enumerate(headers):
                header_cells[k].text = header
                for paragraph in header_cells[k].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
            
            # Option rows
            for j, option in enumerate(options, 1):
                row_cells = option_table.rows[j].cells
                row_cells[0].text = str(j)
                row_cells[1].text = option.get('label', '')
                
                next_node = option.get('next_node_id')
                if next_node:
                    row_cells[2].text = next_node
                elif option.get('stop'):
                    row_cells[2].text = '설문 종료'
                else:
                    row_cells[2].text = '다음 질문'
                
                row_cells[3].text = '예' if option.get('stop') else '아니오'
        
        doc.add_paragraph()  # Space between questions


def _add_flow_diagram_section(doc, workflow):
    """Add flow diagram section"""
    doc.add_heading('3. 분기 흐름도', level=1)
    
    doc.add_paragraph('※ 이 섹션은 워크플로우의 분기 구조를 텍스트로 표현합니다.')
    doc.add_paragraph()
    
    nodes = workflow.get_nodes()
    edges = workflow.get_edges()
    
    # Create node lookup
    node_lookup = {node['id']: node for node in nodes}
    
    doc.add_heading('3.1. 노드 간 연결', level=2)
    
    if edges:
        edge_table = doc.add_table(rows=len(edges) + 1, cols=3)
        edge_table.style = 'Table Grid'
        
        # Header
        header_cells = edge_table.rows[0].cells
        headers = ['출발 노드', '도착 노드', '설명']
        for i, header in enumerate(headers):
            header_cells[i].text = header
            for paragraph in header_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True
        
        # Edge rows
        for i, edge in enumerate(edges, 1):
            row_cells = edge_table.rows[i].cells
            source_node = node_lookup.get(edge['source'], {})
            target_node = node_lookup.get(edge['target'], {})
            
            row_cells[0].text = f"{edge['source']}\\n({source_node.get('title', 'Unknown')})"
            row_cells[1].text = f"{edge['target']}\\n({target_node.get('title', 'Unknown')})"
            row_cells[2].text = '기본 연결'
    else:
        doc.add_paragraph('연결된 엣지가 없습니다.')
    
    doc.add_paragraph()
    
    # Add option-based flows
    doc.add_heading('3.2. 선택지별 분기', level=2)
    
    for node in nodes:
        if node.get('type') == 'mcq' and node.get('options'):
            doc.add_paragraph(f"[{node['title']}]", style='Question')
            
            for option in node['options']:
                flow_text = f"• {option['label']} → "
                
                if option.get('stop'):
                    flow_text += "설문 종료"
                elif option.get('next_node_id'):
                    next_node = node_lookup.get(option['next_node_id'], {})
                    flow_text += f"{option['next_node_id']} ({next_node.get('title', 'Unknown')})"
                else:
                    flow_text += "다음 질문"
                
                doc.add_paragraph(flow_text)
            
            doc.add_paragraph()


def _add_appendix(doc, workflow):
    """Add appendix section"""
    doc.add_heading('4. 부록', level=1)
    
    # Raw JSON data
    doc.add_heading('4.1. 원본 데이터 (JSON)', level=2)
    
    doc.add_paragraph('이 워크플로우의 원본 JSON 데이터:')
    doc.add_paragraph()
    
    # Add JSON as code block (formatted as plain text)
    import json
    json_text = json.dumps(workflow.workflow_data, indent=2, ensure_ascii=False)
    
    # Split long JSON into smaller chunks to avoid Word formatting issues
    chunk_size = 1000
    for i in range(0, len(json_text), chunk_size):
        chunk = json_text[i:i + chunk_size]
        p = doc.add_paragraph(chunk)
        p.style = 'Normal'
        for run in p.runs:
            run.font.name = 'Courier New'
            run.font.size = Pt(9)
    
    # Validation notes
    doc.add_heading('4.2. 검증 참고사항', level=2)
    
    validation_notes = [
        '• 모든 노드는 고유한 ID를 가져야 합니다.',
        '• 객관식 질문은 최소 1개 이상의 선택지가 있어야 합니다.',
        '• next_node_id는 존재하는 노드를 참조해야 합니다.',
        '• 순환 참조가 없는지 확인해야 합니다.',
        '• 시작 노드가 명확히 정의되어야 합니다.',
        '• 고아 노드(연결되지 않은 노드)가 없는지 확인해야 합니다.'
    ]
    
    for note in validation_notes:
        doc.add_paragraph(note)
    
    # Generation info
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph(f'문서 생성일시: {datetime.now().strftime("%Y년 %m월 %d일 %H시 %M분")}')
    doc.add_paragraph('※ 이 문서는 Survey Map 시스템에서 자동 생성되었습니다.')


# Utility function for testing
def test_docx_generation():
    """
    Test function to generate a sample DOCX file
    """
    # Mock workflow data for testing
    class MockUser:
        username = "test_user"
    
    class MockWorkflow:
        def __init__(self):
            self.id = 1
            self.title = "테스트 설문조사"
            self.description = "테스트용 설문조사입니다."
            self.owner = MockUser()
            self.created_at = datetime.now()
            self.updated_at = datetime.now()
            self.version = 1
            self.workflow_data = {
                "nodes": [
                    {
                        "id": "node_1",
                        "title": "나이 확인",
                        "question_text": "당신의 나이는?",
                        "type": "mcq",
                        "options": [
                            {"id": "opt_1", "label": "20대", "next_node_id": "node_2", "stop": False},
                            {"id": "opt_2", "label": "30대", "next_node_id": "node_2", "stop": False}
                        ],
                        "meta": {"x": 100, "y": 100}
                    },
                    {
                        "id": "node_2",
                        "title": "의견",
                        "question_text": "의견을 남겨주세요",
                        "type": "open",
                        "options": [],
                        "meta": {"x": 400, "y": 100}
                    }
                ],
                "edges": [
                    {"source": "node_1", "target": "node_2"}
                ]
            }
        
        def get_nodes(self):
            return self.workflow_data["nodes"]
        
        def get_edges(self):
            return self.workflow_data["edges"]
    
    # Generate test document
    workflow = MockWorkflow()
    output_path = "test_workflow.docx"
    create_workflow_docx(workflow, output_path)
    print(f"Test document generated: {output_path}")


if __name__ == "__main__":
    test_docx_generation()