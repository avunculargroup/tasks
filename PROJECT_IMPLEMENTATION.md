Here is the reformatted text in Markdown with footnotes:

# Project Implementation Plan: Automated Newsletter Generation
## 1 Background and motivation
A team member currently spends ~1 hour each week researching topics, drafting text in ChatGPT, picking or creating images and transferring the result into a Mailjet newsletter template. Even though Mailjet recently introduced an AI assistant that can rewrite, translate or adjust tone of selected text[^1], you still have to manually use ChatGPT, copy‑paste the result and assemble the newsletter. This process is time‑consuming and repetitive and distracts you from more creative tasks.
Recently you noted that you are interested in using MCP servers such as Firecrawl (for web scraping and search) and potentially Search1API to gather data. MCP servers are a model‑context protocol that expose tools (functions) to AI models. For example, the Firecrawl MCP server provides web scraping with custom wait times, batch scraping, deep crawling, structured data extraction and LLM‑powered research[^2]. You also prefer building the front end in Next.js and would like to interface with large language models through OpenRouter, which standardises tool‑calling across providers and allows you to swap models easily[^3][^4]. These preferences must be factored into the design and implementation.
The goal of this project is to build a web application and background workflow that automatically collects relevant information, uses a large language model (LLM) to generate the newsletter text, finds suitable images and then assembles and sends the email through the Mailjet API without relying on the ChatGPT chat interface. The project will start with this single newsletter use‑case and be designed so more workflows can be added later.

## 2 Objectives and scope
### Objectives
* Automate content creation – gather sources (e.g., curated news or blog posts) and summarise them using LLMs. In addition to traditional APIs like NewsAPI, the design should integrate MCP servers for web scraping and search; for example, the Firecrawl MCP server exposes tools for scraping single URLs, performing batch scrapes, deep crawling, and LLM‑powered research[^2]. These sources will feed into an LLM accessed through OpenRouter, which standardises tool‑calling across providers and allows switching models easily[^3]. Prompt templates and brand‑voice examples will ensure the generated summaries match your style.
* Automate image selection – find or generate appealing images that correspond to the stories in the newsletter.
* Assemble and send emails programmatically – generate responsive HTML/MJML templates, create a campaign draft via Mailjet’s /campaigndraft endpoint, add the content, test, and then schedule/send it[^5][^6][^7][^8].
* Provide a simple user interface – allow you to configure the topics for the week, review/edit the generated newsletter and trigger or schedule the send. Because you are comfortable with Next.js, the frontend will be implemented using Next.js. Next.js 16 includes MCP support via the next‑devtools‑mcp package[^9]; although not required for the initial workflow, this opens the door to agent‑assisted development and remote introspection in future iterations.
* Design for extensibility – while the first focus is the newsletter, the architecture should support adding new agent‑based workflows later.
### Out of scope (for the first iteration)
* Complex agent‑design interfaces.
* Deep segmentation or A/B testing of campaigns (Mailjet supports this natively and can be added later).

## 3 Functional requirements
### Requirement
#### Content sourcing
Pull articles or news items from configurable sources. Start with NewsAPI or RSS feeds, but also integrate MCP servers such as Firecrawl to scrape web pages, perform batch scraping, deep crawling and even LLM‑powered research[^2]. Firecrawl exposes endpoints for scraping single URLs, searching the web and extracting structured data via the MCP protocol. These sources should be configurable via the UI.
#### Article selection
Automatically rank or filter the fetched articles. The AI edge article demonstrates using a prompt template in LangChain to extract the ten most important news items from a list[^10]. A similar approach can be used.
#### Summarisation and copy generation
Use a large language model (LLM) accessed through OpenRouter, which supports tool‑calling and model routing[^3]. Convert MCP tool definitions into OpenAI‑compatible functions so the LLM can request the Firecrawl scrape/search tools when needed[^3]. Prompt templates will enforce the newsletter’s brand voice (ChatGPT’s default tone is formal[^1]).

#### Image selection/generation
For each article or section, fetch a suitable image. Options include (1) searching Unsplash via its simple JSON API (described as easy to integrate[^11]), (2) generating original artwork via a stable‑diffusion service, or (3) using the image produced by the article itself. Attribution must be included for Unsplash.
#### Template assembly
Assemble content and images into an MJML or responsive HTML template. Use a base template with placeholders (title, hero image, sections, CTA) and fill it programmatically.
#### Mailjet integration
Create a campaign draft via POST /campaigndraft specifying locale, sender, subject and list ID[^5]; add email content by posting to /campaigndraft/{draft_ID}/detailcontent[^6]; test by posting to /campaigndraft/{draft_ID}/test[^7]; and send via /campaigndraft/{draft_ID}/send[^8].

#### Scheduling and triggering
Allow scheduling (e.g., send every Monday 10 am) and manual triggering from the web UI.
#### User interface
Provide a simple dashboard to configure weekly topics, view/edit the generated newsletter, preview the email and click Send. For the MVP this will be built with Next.js, leveraging its server components and API routes. Although Next.js 16 includes MCP support for coding agents[^9], the UI will initially call the backend services via REST or WebSocket.
#### Logging and error handling
Log each step of the pipeline. Provide error notifications if an API fails (e.g., NewsAPI limits, OpenAI errors, Mailjet rejection).
#### Security and privacy
Store API keys securely (environment variables/Key Vault). Do not store subscriber addresses outside Mailjet. Ensure compliance with email marketing regulations (unsubscribe links and contact properties are handled by Mailjet).

## 4 Non‑functional requirements
* Reliability – the pipeline must run weekly without manual fixes.
* Performance – summarisation and image searches should complete within a few minutes to avoid delays.
* Maintainability – modular code with clear separation of concerns so new workflows can be added.
* Extensibility – adding new sources, additional workflows or segmentation should require minimal changes.
* Legal compliance – respect API license terms (Unsplash images require attribution; Mailjet API terms; OpenAI usage policies) and privacy regulations.

## 5 High‑level system architecture

1. Data sources and search – gather articles via NewsAPI and RSS feeds, but also through MCP servers. The Firecrawl MCP server exposes tools for scraping single pages, batch scraping, deep crawling and executing web searches[^2]. These tools allow the system to fetch content from arbitrary websites when RSS feeds are insufficient.
2. LLM summarisation and selection via OpenRouter – the backend uses OpenRouter to connect to an LLM (e.g., GPT‑4 or Claude). OpenRouter standardises tool‑calling and allows the LLM to request external tools such as firecrawl_scrape or firecrawl_search by converting MCP tool definitions to OpenAI‑compatible functions[^3][^12]. Prompts instruct the LLM to pick the most relevant stories and summarise them in your brand voice[^10].
3. Image selection/generation – call the Unsplash API to search for images relevant to each section (it offers simple endpoints to search or list photos[^11]), or use generative services such as Stable Diffusion/DALL·E to create original artwork. The LLM may propose image prompts or keywords based on the article summaries.
4. Template assembly – a template engine (e.g., MJML + Jinja2) fills placeholders with the summarised text, images and dynamic data such as the date. The result is compiled into HTML ready for email.
5. Campaign management – using the Mailjet API, a new campaign draft is created. The HTML content is attached, a test email is sent, and upon approval the campaign is scheduled or immediately sent to the contact list[^5][^6][^7][^8].
6. Next.js user interface – a lightweight web application built with Next.js provides controls to set topics, review content, approve edits, and start or schedule the send. Next.js server actions or API routes call the backend services to fetch news, trigger the LLM summarisation pipeline and send emails. In development, Next.js’ MCP support (next‑devtools‑mcp) can be enabled to let an agent inspect the app’s state and logs[^13].
7. Workflow orchestrator – a job scheduler (e.g., Celery beat, Cron or serverless timers) triggers the pipeline at predefined intervals. For complex workflows, an orchestrator such as Airflow or LangChain’s AgentExecutor can coordinate tasks, including calls to MCP servers.

## 6 Implementation details
### 6.1 Technology stack
* Programming language – Python is recommended because it has mature libraries for LLM integration (openai, langchain), web development (FastAPI), template rendering (Jinja2, mjml wrapper), and Mailjet’s official SDK.
* LLM integration – Use OpenRouter as the interface to large language models. OpenRouter supports tool‑calling across providers and allows you to route requests to different models (GPT‑4, Claude, Gemini, etc.) while presenting a unified API[^3][^4]. You can convert MCP tools to OpenAI‑compatible functions so the LLM can call firecrawl_scrape or firecrawl_search when it needs to fetch web content[^3]. Prompt templates should include few‑shot examples to ensure the LLM returns structured output[^10].
* Content sources – Start with NewsAPI, which provides news articles filtered by query and date. The AI edge article shows how to call newsapi.get_everything() with parameters such as q, from_param and to[^14]. To supplement these, integrate the Firecrawl MCP server, which supports scraping single URLs, batch scraping, deep crawling and web searching[^2]. This allows the system to retrieve information from arbitrary websites beyond your normal RSS feeds.
* Image API – Use the Unsplash API. Register an app and use the /search/photos endpoint to fetch images by keyword. The API is modern and easy to integrate[^11].
* Template engine – Use MJML for responsive email design. Predefine a template with placeholders for header, sections and footer. Use jinja2 to inject content.
* Mail sending – Use Mailjet’s REST API via their Python SDK. Call create_campaign_draft(), add_detail_content(), test_campaign() and send_campaign() functions corresponding to the endpoints described earlier[^5][^6][^7][^8].
* Web framework – Use FastAPI for the backend that orchestrates LLM calls, Firecrawl scrapes and Mailjet integration. Build the frontend with Next.js, which offers server components, API routes and built‑in MCP support via the next‑devtools‑mcp package[^9]. For styling and UI components, incorporate Tailwind CSS and shadcn/ui. Tailwind is a utility‑first CSS framework packed with classes like flex, pt‑4, text‑center and rotate‑90 that can be composed to build any design directly in your markup[^15]. Shadcn/ui is a collection of accessible React components built with Radix UI primitives and styled with Tailwind for Next.js applications, and you copy the actual TypeScript source code into your project so you fully own and can customise the components[^16]. The Next.js app will display a dashboard for configuration and preview, and call backend APIs to trigger the pipeline. This separation allows the heavy LLM work to run in Python while the UI leverages your existing Next.js skills and modern styling.
* Scheduling – Use Celery with celery beat or Linux cron jobs to run the pipeline weekly. For serverless deployments, AWS EventBridge or Azure Functions Timer triggers can schedule the tasks.
* Database & Auth – Use Supabase instead of a local SQLite or PostgreSQL instance. Each Supabase project comes with a dedicated Postgres database plus auto‑generated REST APIs, built‑in authentication and user management, edge functions, a realtime API and file storage[^17]. Supabase extends Postgres with realtime functionality[^18] and integrates authentication using JSON Web Tokens with row‑level security policies[^19], allowing you to restrict access on a per‑user basis. You can store configuration, newsletter drafts and logs securely in the Supabase database and use Supabase Auth to manage dashboard users. Content may still be saved in Markdown/HTML files if desired.

### 6.2 Workflow steps
1. Configuration – In the UI, choose topics and optionally input keywords for the upcoming newsletter. Store these preferences.
2. Fetch articles – At the scheduled time, call NewsAPI (or other RSS feeds) to collect recent articles for the topics. When you need content from specific websites or when NewsAPI doesn’t cover a source, call Firecrawl’s firecrawl_scrape or firecrawl_search tools via the MCP client. These tools can scrape pages, perform search queries and return structured data[^2]. Handle API rate limits and deduplicate results.
3. Select top news – Use LangChain (or another agent framework) with prompts via OpenRouter to instruct the LLM to pick the most relevant stories from the list and return structured output[^10]. When the LLM needs additional context not present in the article list, it can request firecrawl_scrape or firecrawl_search through OpenRouter’s tool‑calling interface[^3].
4. Summarise content – For each selected article:
    * Extract the article text. If the article was obtained via NewsAPI or RSS, use a local scraper (newspaper3k/BeautifulSoup) to extract the body. If the article is from a site you accessed via Firecrawl, use Firecrawl’s structured output directly.
    * Send the text to the LLM via OpenRouter, including a prompt that asks for a concise summary and commentary in the desired tone. Provide your brand voice guidelines and allow the LLM to call Firecrawl again if additional context is needed. This leverages OpenRouter’s tool‑calling capabilities to interleave LLM reasoning with external data retrieval[^3].
5. Generate images – For each summary, call the Unsplash API with keywords extracted from the article (e.g., “artificial intelligence” or the main subject). Select the highest‑quality image and save the URL. Alternatively call a Stable Diffusion API to generate an original image. Always attribute the photographer when using Unsplash.
6. Assemble newsletter – Render the MJML template with the generated content. Include a header image, table of contents, separate sections for each article with title, summary, image and link, and a call‑to‑action or editorial note. Convert MJML to HTML.
7. Create campaign draft – Use Mailjet’s API to create a campaign draft. Provide the locale, sender name/email, subject line and contacts list ID[^5]. Include a segment ID if the campaign is targeted.
8. Add email content – POST to /campaigndraft/{draft_ID}/detailcontent with the HTML and text versions of the newsletter[^6].
9. Test – POST to /campaigndraft/{draft_ID}/test with a list of test recipients to preview the newsletter[^7]. The UI should display the test email or forward it to you for review.
10. Approval and send – Once approved in the UI, send the campaign via /campaigndraft/{draft_ID}/send[^8]. Optionally allow scheduling by specifying a send time.
11. Logging and notifications – Record each run and send status. Notify you on success or failure (e.g., via email or dashboard alert).

### 6.3 Prompt design and brand voice
* The Mailjet article warns that ChatGPT’s default voice is formal and may not match a brand’s tone[^1]. Design prompts that include examples of your past newsletters to guide the model’s style (few‑shot prompting). Use parameters to control temperature and length.
* Include guidelines on tone (e.g., conversational, professional) and a call‑to‑action at the end. Use LangChain’s prompt templates so that the same structure can be reused weekly.
* For languages other than English, test the translation capabilities of the LLM. Mailjet’s AI assistant supports multiple languages[^1]; your model should provide similar translation quality.

## 7 Project schedule
| Phase | Duration (approx.) | Key activities |
| --- | --- | --- |
| Requirements & design | 1 week | Meet with stakeholders to refine requirements, finalise topics, choose data sources and decide on image strategy. Design high‑level architecture and select technology stack. |
| Environment setup | 1 week | Provision development environment, obtain API keys (NewsAPI, OpenAI, Unsplash, Mailjet), set up repository and CI/CD pipeline. |
| Content pipeline implementation | 2 weeks | Implement data fetching, article selection (LangChain), summarisation prompts and image retrieval. Write unit tests and handle errors. |
| Template and Mailjet integration | 1 week | Design MJML template, implement template rendering, integrate Mailjet API endpoints for draft creation, content upload, testing and sending. |
| Web interface development | 1 week | Develop a minimal front‑end for topic configuration, previewing the generated newsletter and approving/scheduling sends. Integrate authentication if required. |
| Testing and refinement | 1 week | End‑to‑end testing with your contact list, fix issues, refine prompts for tone and content quality, and optimise performance. |
| Deployment and training | 1 week | Deploy the system to production (e.g., a cloud VM or container platform), schedule the weekly jobs and provide user training/documentation. |

## 8 Risks and mitigation
| Risk | Mitigation |
| --- | --- |
| LLM inaccuracies or hallucinations | Use reliable data sources; cross‑check critical facts; require manual approval before sending; keep summaries concise. |
| API limits or downtime | Cache article responses; implement retries and back‑off; display errors in the UI; store a fallback newsletter from the previous week. |
| Brand voice inconsistency | Develop clear prompt templates with examples; review and adjust prompts regularly; include editing capabilities in the UI. |
| Image licensing/compliance | Use Unsplash under its API terms (include attribution). For generative models, ensure that outputs are appropriate. |
| Privacy and compliance | Use Mailjet to store and manage subscriber data; include unsubscribe links; avoid storing contact details locally; comply with GDPR/Spam laws. |
| MCP complexity and session management | Interacting with MCP servers is stateful and more complex than simple REST calls[^12]. Use well‑tested client libraries (e.g., the Python mcp package) and encapsulate session handling in a service layer. Include retries and robust error handling to deal with rate limits and network issues[^20]. |

## 9 Future enhancements
* Topic discovery – automatically infer trending topics from social media or analytics and suggest them for newsletters.
* Multi‑segment newsletters – build different versions of the newsletter for different subscriber segments (e.g., beginners vs. advanced readers), using Mailjet’s segmentation features.
* A/B testing – integrate with Mailjet’s A/B testing APIs to test subject lines or layouts.
* Analytics dashboard – display open/click rates pulled from Mailjet’s statistics endpoint and use this data to refine content.
* Multi‑channel distribution – publish the newsletter as a blog post, LinkedIn article or social post simultaneously.
* Voice cloning or audio version – generate audio summaries (text‑to‑speech) and embed them in the email or host them externally.

## 10 Conclusion
Automating your newsletter creation will greatly reduce repetitive manual work and allow you to focus on curating and commenting on content rather than assembling it. By combining curated data sources, LLM summarisation, simple image APIs and Mailjet’s campaign endpoints, you can build a reliable pipeline that produces a polished newsletter every week. The first iteration described here lays the foundation for more advanced agent‑based workflows, such as generating custom reports or repurposing content across multiple platforms.

[^1]: [Mailjet's AI Assistant – Mailjet Help Center](https://documentation.mailjet.com/hc/en-us/articles/35526276229531-Mailjet-s-AI-Assistant)
[^2]: [Firecrawl MCP server - Portkey Docs](https://portkey.ai/docs/integrations/mcp-servers/firecrawl-mcp-server)
[^3]: [Using MCP Servers with OpenRouter | OpenRouter | Documentation](https://openrouter.ai/docs/guides/guides/mcp-servers)
[^4]: [Tool & Function Calling | Use Tools with OpenRouter | OpenRouter | Documentation](https://openrouter.ai/docs/guides/features/tool-calling)
[^5]: [Send campaigns using drafts](https://dev.mailjet.com/email/guides/send-campaign-drafts/%23create-a-campaign-draft)
[^6]: [Send campaigns using drafts](https://dev.mailjet.com/email/guides/send-campaign-drafts/%23add-email-contents)
[^7]: [Send campaigns using drafts](https://dev.mailjet.com/email/guides/send-campaign-drafts/%23test-your-campaign)
[^8]: [Send campaigns using drafts](https://dev.mailjet.com/email/guides/send-campaign-drafts/%23send-the-campaign)
[^9]: [Guides: Next.js MCP Server | Next.js](https://nextjs.org/docs/app/guides/mcp)
[^10]: [Deep Dive: How to Automate Writing Newsletters with LangChain, Stable Diffusion and DiaChat](https://newsletter.theaiedge.io/p/deep-dive-how-to-automate-writing)
[^11]: [Unsplash Image API | Free HD Photo API](https://unsplash.com/developers)
[^12]: [Using MCP Servers with OpenRouter | OpenRouter | Documentation](https://openrouter.ai/docs/guides/guides/mcp-servers)
[^13]: [Guides: Next.js MCP Server | Next.js](https://nextjs.org/docs/app/guides/mcp)
[^14]: [Deep Dive: How to Automate Writing Newsletters with LangChain, Stable Diffusion and DiaChat](https://newsletter.theaiedge.io/p/deep-dive-how-to-automate-writing)
[^15]: [Tailwind CSS - Rapidly build modern websites without ever leaving your HTML.](https://tailwindcss.com/)
[^16]: [Shadcn UI React Components](https://www.shadcn.io/ui)
[^17]: [Supabase Platform | Supabase Docs](https://supabase.com/docs/guides/platform)
[^18]: [Database | Supabase Docs](https://supabase.com/docs/guides/database/overview)
[^19]: [Auth | Supabase Docs](https://supabase.com/docs/guides/auth)
[^20]: [Firecrawl MCP server - Portkey Docs](https://portkey.ai/docs/integrations/mcp-servers/firecrawl-mcp-server)
