"""
MCP 서버 프롬프트 및 지침 정의
"""

# MCP 서버 지침
MCP_INSTRUCTIONS = """
    
     RULES:
        1) 모든 작업 시작 전에 반드시 project_meta()를 호출하여 프로젝트 메타 정보를 가져와라.
        2) 이후 다른 tool 호출 시 project_meta에서 받은 데이터를 파라미터로 넘겨라.
     
    """
