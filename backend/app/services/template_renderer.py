 from pathlib import Path
 from typing import Tuple

 from jinja2 import Environment, FileSystemLoader, select_autoescape

 from app.models.newsletter import NewsletterDraft


 class TemplateRenderer:
     def __init__(self, template_path: Path):
         self.env = Environment(
             loader=FileSystemLoader(str(template_path)),
             autoescape=select_autoescape(["html", "xml"]),
         )

     def render(self, draft: NewsletterDraft) -> Tuple[str, str]:
         template = self.env.get_template("newsletter.html.j2")
         html = template.render(draft=draft)
         text_sections = [f"{section.title}\n{section.summary}\n{section.article_url}" for section in draft.sections]
         text = f"{draft.subject}\n\n" + "\n\n".join(text_sections)
         return html, text
