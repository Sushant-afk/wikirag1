from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableStructureOptions, TableFormerMode
from docling.chunking import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from transformers import AutoTokenizer
from docling_core.types.doc import DoclingDocument


PDF_PATH = './input_docs/Cristiano_Ronaldo.pdf'
OUTPUT_PATH = 'doclingdocs'

CHUNK_TOKEN_LIMIT = 600

def parse_pdf_save(pdf_path: str):
    pipelineOptions = PdfPipelineOptions(
        # do_ocr=True,
        generate_picture_images=True,
        do_table_structure=True,
        do_formula_enrichment=True,
        images_scale=1.5,
        table_structure_options=TableStructureOptions(
            mode=TableFormerMode.ACCURATE
        )
    )

    # print("pipelineOptions ", pipelineOptions)

    converter = DocumentConverter(
        allowed_formats=[InputFormat.PDF], 
        format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipelineOptions)
    })

    # print("converter ", converter)

    try:
        doc = converter.convert(pdf_path).document
        doc.save_as_json(f"{OUTPUT_PATH}/docling_document1.json")
        return doc
    except Exception as e:
        print('error occured: ', e)

    return


def chunker_creator():
    hf_tokenizer = AutoTokenizer.from_pretrained(
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    tokenizer = HuggingFaceTokenizer(
        tokenizer=hf_tokenizer,
        max_tokens=CHUNK_TOKEN_LIMIT
    )
    chunker = HybridChunker(
        tokenizer=tokenizer,
        merge_peers=True,
        repeat_table_header=True
    )
    return chunker


def mega_chunker(doc, chunker):
    chunked_data = []
    for i, chunk in enumerate(chunker.chunk(doc)):
        origin = getattr(chunk.meta, "origin", None)
        filename = getattr(origin, "filename", None)

        chunked_data.append({
            "text": chunker.contextualize(chunk),
            # "raw_text": chunk.text,
            "heading": getattr(chunk.meta, "headings", []),
            "filename": filename,
            # "pages": [],
            "chunk_index": i + 1
        })

    print("mega_chunker() chunking done ", len(chunked_data), "\n", chunked_data[0], "\n")
    return chunked_data


def parse_chunk():
    # doc = parse_pdf_save()
    doc = DoclingDocument.load_from_json(
            filename=f"{OUTPUT_PATH}/docling_document1.json"
        )
    print("parse_chunk() document loaded")

    chunker = chunker_creator()
    print("parse_chunk() chunker created")


    # chunk = list(chunker.chunk(doc))
    # print(chunk[0].model_dump_json(indent=2))


    return mega_chunker(doc, chunker)

