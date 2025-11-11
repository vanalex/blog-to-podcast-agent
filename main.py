import os
from uuid import uuid4
import streamlit as st
from elevenlabs import ElevenLabs
from firecrawl import FirecrawlApp

# LangChain / LangGraph Imports
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END
from typing import TypedDict

# Streamlit Setup
st.set_page_config(page_title="📰 ➡️ 🎙️ Blog to Podcast", page_icon="🎙️")
st.title("📰 ➡️ 🎙️ Blog to Podcast Agent")

# Sidebar for API Keys
st.sidebar.header("🔑 API Keys")
openai_key = st.sidebar.text_input("OpenAI API Key", type="password")
elevenlabs_key = st.sidebar.text_input("ElevenLabs API Key", type="password")
firecrawl_key = st.sidebar.text_input("Firecrawl API Key", type="password")

# Blog URL Input
url = st.text_input("Enter Blog URL:", "")

# Generate Button
if st.button("🎙️ Generate Podcast", disabled=not all([openai_key, elevenlabs_key, firecrawl_key])):
    if not url.strip():
        st.warning("Please enter a blog URL")
    else:
        with st.spinner("Scraping blog and generating podcast..."):
            try:
                # Set API keys
                os.environ["OPENAI_API_KEY"] = openai_key
                os.environ["FIRECRAWL_API_KEY"] = firecrawl_key

                # --- Step 1: Scrape the blog using Firecrawl ---
                fc = FirecrawlApp(api_key=firecrawl_key)
                crawl_result = fc.scrape(url)

                # Handle Document object response
                if hasattr(crawl_result, 'markdown'):
                    blog_text = crawl_result.markdown
                elif hasattr(crawl_result, 'content'):
                    blog_text = crawl_result.content
                elif isinstance(crawl_result, dict):
                    blog_text = crawl_result.get("markdown") or crawl_result.get("content", "")
                else:
                    blog_text = str(crawl_result)

                if not blog_text.strip():
                    raise ValueError("Unable to extract text from the blog.")

                # --- Step 2: Build a LangGraph summarization agent ---
                llm = ChatOpenAI(model="gpt-4o", temperature=0.7, openai_api_key=openai_key)

                # Define state schema
                class PodcastState(TypedDict):
                    blog_text: str
                    summary: str

                def summarize_blog(state: PodcastState):
                    """LLM node: Summarize scraped blog text."""
                    messages = [
                        SystemMessage(content=(
                            "You are a professional podcast scriptwriter. "
                            "Summarize the given blog content into an engaging, conversational script "
                            "of no more than 2000 characters suitable for a podcast narration."
                        )),
                        HumanMessage(content=state["blog_text"]),
                    ]
                    summary = llm.invoke(messages).content
                    return {"summary": summary}

                # --- Step 3: Define and run LangGraph ---
                graph = StateGraph(PodcastState)
                graph.add_node("summarize", summarize_blog)
                graph.set_entry_point("summarize")
                graph.add_edge("summarize", END)
                app = graph.compile()
                result = app.invoke({"blog_text": blog_text, "summary": ""})

                summary = result["summary"]

                # --- Step 4: Convert text to audio with ElevenLabs ---
                client = ElevenLabs(api_key=elevenlabs_key)
                audio_generator = client.text_to_speech.convert(
                    text=summary,
                    voice_id="JBFqnCBsd6RMkjVDRZzb",
                    model_id="eleven_multilingual_v2",
                )

                audio_chunks = []
                for chunk in audio_generator:
                    if chunk:
                        audio_chunks.append(chunk)
                audio_bytes = b"".join(audio_chunks)

                # --- Step 5: Display results ---
                st.success("✅ Podcast generated successfully!")
                st.audio(audio_bytes, format="audio/mp3")

                st.download_button(
                    "⬇️ Download Podcast",
                    audio_bytes,
                    "podcast.mp3",
                    "audio/mp3"
                )

                with st.expander("📄 Podcast Summary"):
                    st.write(summary)

            except Exception as e:
                st.error(f"Error: {e}")

