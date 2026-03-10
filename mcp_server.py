from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field
from typing import List

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}


@mcp.tool(name = "read_document", description = "read a document using the document id")
def read_doc_content(doc_id: str = Field(description="Id of the document to read")) -> str:
    """Reads a document and returns its contents"""
    if doc_id not in docs:
        return f"Document {doc_id} not found"
    return docs[doc_id]


@mcp.tool(
    name =  "edit_document",
    description = "edit a document using document id and replacing the content with a new content"
)
def edit_doc_content(doc_id:  str = Field(description="Id of the document to read"), content: str= Field(description="new content to put in the document")) -> str:
    """Edits a document and returns the new contents"""
    if doc_id not in docs:
        raise ValueErrro(f"Document {doc_id} not found")
    docs[doc_id] = content
    return f"Document {doc_id} updated"


@mcp.resource("docs://documents", mime_type="application/json")
async def read_resource() -> List[str]:
    """Reads a resource and returns its contents"""
    return list(docs.keys())


@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
async def read_document(doc_id: str) -> str:
    """Returns the contents of a document"""
    if doc_id not in docs:
        raise ValueError(f"Document {doc_id} not found")
    return docs[doc_id]
    
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format."
)
def format_document(
    doc_id: str = Field(description="Id of the document to format")
) -> list[base.Message]:
    prompt = f"""
Your goal is to reformat a document to be written with markdown syntax.

The id of the document you need to reformat is:
<document_id>
{doc_id}
</document_id>

Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
Use the 'edit_document' tool to edit the document. After the document has been reformatted...
"""
    
    return [
        base.UserMessage(prompt)
    ]
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
