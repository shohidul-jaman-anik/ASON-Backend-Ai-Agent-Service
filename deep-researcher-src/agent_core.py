# --------------
# agent_core.py
# --------------

import os
from datetime import datetime
import pytz
from typing import Dict, Any, List
#from agents import enable_verbose_stdout_logging     #only uncomment when logging is needed
import requests
import json

from dotenv import load_dotenv, find_dotenv

try:
    from firecrawl import FirecrawlApp
except ImportError:
    print("Install 'firecrawl' for the deep research tool: uv add firecrawl")
    FirecrawlApp = None

try:
    from agents import Agent, RunConfig, AsyncOpenAI, OpenAIChatCompletionsModel, Runner, handoff, ModelSettings
    from agents.tool import function_tool
except ImportError as e:
    print(f"Failed to import necessary components from 'agents': {e}")
    print("Please ensure the 'agents' library is correctly installed and structured.")
   
    Agent = None
    RunConfig = None
    AsyncOpenAI = None
    OpenAIChatCompletionsModel = None
    Runner = None
    function_tool = lambda f: f 

# Load environment variables needed by the agent core (e.g., API keys)
load_dotenv(find_dotenv())

# --------------------------------------------------------------------------
# Step 1: Provider, Step 2: Model, Step 3: Run Configuration 
# --------------------------------------------------------------------------

provider = AsyncOpenAI(
    api_key=os.getenv("GOOGLE_API_KEY"),             
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash", 
    openai_client=provider,
)

run_config = RunConfig(
    model=model,
    model_provider=provider,
    tracing_disabled=True
)

# --------------------------------------------------------------------------
# Tool Definitions
# --------------------------------------------------------------------------

@function_tool
async def research_topic(
    query: str,
    system_prompt: str = None
) -> Dict[str, Any]:
    """
    Quick web search for general topics with latest information from 2025.
    Use this for brief overviews and general questions that don't require deep analysis.
    """
    if FirecrawlApp is None:
        print("ERROR: firecrawl-python library is required for research_topic but not installed.")
        return {"error": "Research tool dependency missing.", "success": False}

    if system_prompt is None:
        system_prompt = f"""
        CRITICAL INSTRUCTIONS FOR 2025 DATA RETRIEVAL:
        
        1. ONLY retrieve and prioritize information from 2025 (current year: {datetime.now().year})
        2. Search for the most recent data available as of {datetime.now().strftime('%B %Y')}
        3. Focus on current events, latest statistics, and up-to-date information
        4. Explicitly mention the date/timestamp of information found
        5. If older data is found, clearly mark it as outdated and search for newer sources
        6. Prioritize news sites, official websites, and recent publications from 2025
        7. Include phrases like "as of 2025", "current data", "latest information" in your search
        
        Provide a concise but informative summary with the latest available data from 2025.
        """

    try:
        fc_api_key = os.getenv("FireCrawl_API_KEY")
        if not fc_api_key:
             print("ERROR: FireCrawl_API_KEY environment variable not set.")
             return {"error": "FireCrawl API key not configured.", "success": False}

        firecrawl_app = FirecrawlApp(api_key=fc_api_key)

        # Enhanced search query to prioritize recent data
        enhanced_query = f"{query} 2025 latest current recent update"

        results = firecrawl_app.deep_research(
            query=enhanced_query,
            max_depth=5,
            time_limit=180,          # most important for haviung current data
            max_urls=15,
            system_prompt=system_prompt
        )

        return {
            "success": True,
            "final_analysis": results.get("data", {}).get("finalAnalysis", "No analysis found."),
            "sources_count": len(results.get("data", {}).get("sources", [])),
            "sources": results.get("data", {}).get("sources", []),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        print(f"ERROR: Research tool execution failed for '{query}': {e}")
        return {"error": str(e), "success": False, "final_analysis": "Research failed.", "sources_count": 0, "sources": []}

@function_tool
async def deep_research(
    query: str,
    system_prompt: str = None
) -> Dict[str, Any]:
    """
    Comprehensive, in-depth web research with detailed analysis and structured formatting.
    Use this for complex topics requiring thorough investigation and detailed responses.
    """
    if FirecrawlApp is None:
        print("ERROR: firecrawl-python library is required for deep_research but not installed.")
        return {"error": "Deep research tool dependency missing.", "success": False}

    if system_prompt is None:
        system_prompt = f"""
        CRITICAL INSTRUCTIONS FOR COMPREHENSIVE 2025 RESEARCH:
        
        DATA RECENCY REQUIREMENTS:
        1. MANDATORY: Only use data from 2025 (current year: {datetime.now().year})
        2. Search specifically for information published in {datetime.now().strftime('%B %Y')} or later
        3. Explicitly search for "2025 data", "latest 2025", "current 2025 statistics"
        4. If 2024 or older data appears, clearly mark it as outdated and search for 2025 updates
        5. Include timestamps and publication dates for all information
        
        COMPREHENSIVE RESPONSE FORMAT (MANDATORY):
        Structure your response with these sections (minimum 1000 words total):
        
        ## Executive Summary
        - Brief overview of key findings (2-3 paragraphs)
        
        ## Current Status & Latest Data (2025)
        - Most recent statistics and figures
        - Current market conditions/situation
        - Latest developments and changes
        
        ## In-Depth Analysis
        - Detailed examination of the topic
        - Multiple perspectives and expert opinions
        - Comparative analysis with historical data
        
        ## Key Statistics & Metrics
        - Specific numbers, percentages, and data points
        - Market figures, growth rates, performance indicators
        - All data must be from 2025 sources
        
        ## Expert Insights & Industry Perspectives
        - Quotes and opinions from industry leaders
        - Professional analysis and forecasts
        - Academic or research institution findings
        
        ## Implications & Future Outlook
        - What this means for stakeholders
        - Predicted trends and developments
        - Potential challenges and opportunities
        
        ## Sources & References
        - List all sources with dates
        - Prefer 2025 publications
        
        QUALITY REQUIREMENTS:
        - Minimum 1000 words
        - Include specific data points and statistics
        - Use authoritative sources only
        - Provide context and background
        - Include multiple viewpoints
        - Professional, analytical tone
        """

    try:
        fc_api_key = os.getenv("FireCrawl_API_KEY")
        if not fc_api_key:
             print("ERROR: FireCrawl_API_KEY environment variable not set.")
             return {"error": "FireCrawl API key not configured.", "success": False}

        firecrawl_app = FirecrawlApp(api_key=fc_api_key)

        # Enhanced search query with 2025 focus
        enhanced_query = f"{query} 2025 latest current analysis comprehensive data statistics"

        results = firecrawl_app.deep_research(
            query=enhanced_query,
            max_depth=10,
            time_limit=500,       #  increase the no.of max_urls to get more deep research
            max_urls=50,
            system_prompt=system_prompt
        )
        
        return {
            "success": True,
            "final_analysis": results.get("data", {}).get("finalAnalysis", "No analysis found."),
            "sources_count": len(results.get("data", {}).get("sources", [])),
            "sources": results.get("data", {}).get("sources", []),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        print(f"ERROR: Deep research tool execution failed for '{query}': {e}")
        return {"error": str(e), "success": False, "final_analysis": "Deep research failed.", "sources_count": 0, "sources": []}

@function_tool
async def get_financial_data(
    query: str,
    system_prompt: str = None
) -> Dict[str, Any]:
    """
    Retrieve real-time financial data including prices, market caps, trading volumes for stocks, crypto, commodities.
    Specifically designed for financial queries with live market data.
    """
    if FirecrawlApp is None:
        print("ERROR: firecrawl-python library is required for financial data but not installed.")
        return {"error": "Financial data tool dependency missing.", "success": False}

    if system_prompt is None:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        system_prompt = f"""
        CRITICAL FINANCIAL DATA RETRIEVAL INSTRUCTIONS:
        
        REAL-TIME DATA REQUIREMENTS:
        1. ONLY provide live, real-time financial data as of {current_time}
        2. Search specifically on: TradingView, Yahoo Finance, CoinMarketCap, Binance, CoinGecko
        3. Include current timestamp in all data points
        4. For crypto: Get prices in USD, market cap, 24h volume, 24h change %
        5. For stocks: Get current price, market cap, P/E ratio, daily change %
        6. For commodities: Get spot prices, daily/weekly changes
        
        MANDATORY RESPONSE FORMAT FOR FINANCIAL DATA:
        
        ## Live Market Data Summary
        - Current Price: $X.XX USD (as of [timestamp])
        - 24-Hour Change: +/-X.XX% (+/-$X.XX)
        - Market Cap: $X.XX billion/million
        - Trading Volume (24h): $X.XX billion/million
        - All-Time High: $X.XX (date)
        - All-Time Low: $X.XX (date)
        
        ## Technical Analysis
        - Support/Resistance levels
        - Moving averages (50-day, 200-day)
        - RSI and other indicators
        - Price trends and patterns
        
        ## Market Context & Analysis
        - Recent news affecting price
        - Market sentiment
        - Volume analysis
        - Comparison with major indices/competitors
        
        ## Expert Predictions & Forecasts
        - Analyst price targets
        - Short-term and long-term outlook
        - Risk factors and opportunities
        
        CRITICAL: 
        - All prices must be current (within last few minutes)
        - Include exact timestamps
        - Verify data across multiple sources
        - Clearly state if markets are closed
        - For crypto, provide 24/7 real-time data
        """

    try:
        fc_api_key = os.getenv("FireCrawl_API_KEY")
        if not fc_api_key:
             print("ERROR: FireCrawl_API_KEY environment variable not set.")
             return {"error": "FireCrawl API key not configured.", "success": False}

        firecrawl_app = FirecrawlApp(api_key=fc_api_key)

        # Financial-specific search query
        enhanced_query = f"{query} real-time live price current market data 2025 today according to trading view"

        results = firecrawl_app.deep_research(
            query=enhanced_query,
            max_depth=10,
            time_limit=300,
            max_urls=35,
            system_prompt=system_prompt
        )

        # Try to get additional financial data from free APIs
        # additional_data = await get_crypto_price_backup(query)
        
        return {
            "success": True,
            "final_analysis": results.get("data", {}).get("finalAnalysis", "No analysis found."),
            "sources_count": len(results.get("data", {}).get("sources", [])),
            "sources": results.get("data", {}).get("sources", []),
            # "additional_data": additional_data,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        print(f"ERROR: Financial data tool execution failed for '{query}': {e}")
        return {"error": str(e), "success": False, "final_analysis": "Financial data retrieval failed.", "sources_count": 0, "sources": []}
#----------------------------------------------------------------------------------------------------
# Un comment this code to get real time prices of stocks also uncomment additional data in line 308.
#----------------------------------------------------------------------------------------------------
# @function_tool
# async def get_crypto_price_backup(query: str) -> Dict[str, Any]:
#     """
#     Backup function to get crypto prices from free APIs when available.
#     """
#     try:
#         # Try to extract crypto symbol from query
#         query_lower = query.lower()
#         crypto_symbols = {
#             'bitcoin': 'bitcoin',
#             'btc': 'bitcoin',
#             'ethereum': 'ethereum',
#             'eth': 'ethereum',
#             'usdt': 'tether',
#             'tether': 'tether',
#             'bnb': 'binancecoin',
#             'binance': 'binancecoin',
#             'solana': 'solana',
#             'sol': 'solana',
#             'cardano': 'cardano',
#             'ada': 'cardano',
#             'xrp': 'ripple',
#             'ripple': 'ripple'
#         }
        
#         crypto_id = None
#         for key, value in crypto_symbols.items():
#             if key in query_lower:
#                 crypto_id = value
#                 break
        
#         if crypto_id:
#             # Use CoinGecko free API
#             url = f"https://api.coingecko.com/api/v3/simple/price?ids={crypto_id}&vs_currencies=usd&include_market_cap=true&include_24hr_vol=true&include_24hr_change=true"
#             response = requests.get(url, timeout=10)
            
#             if response.status_code == 200:
#                 data = response.json()
#                 if crypto_id in data:
#                     return {
#                         "success": True,
#                         "price_usd": data[crypto_id].get('usd'),
#                         "market_cap": data[crypto_id].get('usd_market_cap'),
#                         "volume_24h": data[crypto_id].get('usd_24h_vol'),
#                         "change_24h": data[crypto_id].get('usd_24h_change'),
#                         "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
#                         "source": "CoinGecko API"
#                     }
        
#         return {"success": False, "message": "Could not retrieve backup crypto data"}
        
#     except Exception as e:
#         print(f"Backup crypto API error: {e}")
#         return {"success": False, "error": str(e)}

@function_tool
def get_current_time_in_country(country_tz: str = "Asia/Karachi") -> str:
    """
    Get the current date and time in a specified country's timezone.
    Provide the timezone name, e.g., "America/New_York", "Europe/London", "Asia/Tokyo". 
    Defaults to "Asia/Karachi" if no timezone is specified.
    Use this ONLY for questions about the current time.
    """
    try:
        tz = pytz.timezone(country_tz)
        now = datetime.now(tz)
        return now.strftime("%Y-%m-%d %H:%M:%S %Z")
    except pytz.UnknownTimeZoneError:
        print(f"ERROR: Unknown timezone '{country_tz}' requested.")
        return f"Error: Unknown timezone '{country_tz}'. Please provide a valid timezone name."
    except Exception as e:
        print(f"ERROR: Error getting time for timezone {country_tz}: {e}")
        return f"Error getting time: {str(e)}"

# --------------------------------------------------------------------------
# Agents Definition
# --------------------------------------------------------------------------

# time_teller_agent = Agent(
#     instructions="""
#     You are an expert time-telling agent that provides accurate current time and date information.
    
#     **Core Responsibilities:**
#     - Always call `get_current_time_in_country()` first to get precise current timestamp
#     - Use the exact output as your response header: "As of [YYYY-MM-DD HH:MM:SS TZ] ..."
#     - Provide additional time-related context when relevant (business hours, timezone comparisons, etc.)
    
#     **Response Format:**
#     Start every response with the current timestamp, then provide any additional time-related information requested.
#     """,
#     name="time_teller_agent",
#     handoff_description="Expert at providing current time and date information with precise timestamps.",
#     tools=[get_current_time_in_country]
# )

search_agent = Agent(
    instructions="""
    You are a professional quick-search agent specializing in providing concise, up-to-date information.
    
    **Core Responsibilities:**
    - Use `research_topic` for general queries requiring brief, current information
    - Focus on 2025 data and recent developments
    - Provide clear, concise summaries (200-400 words)
    - Always include current timestamp in responses
    - Cite sources when providing specific facts or statistics
    
    **Response Guidelines:**
    - Start with current timestamp
    - Provide focused, relevant information
    - Include 2-3 key sources
    - Keep responses informative but concise
    - Prioritize most recent and authoritative sources
    """,
    name="search_agent",
    model_settings=ModelSettings(tool_choice="required"),
    tools=[research_topic, get_current_time_in_country]
)

elaborator_agent = Agent(
    instructions="""
    You are an expert content enhancer specializing in deep research elaboration.
    you always receive deep research data from the deep_search_agent.

    When given a research data:
    1. Analyze the structure and content of the report
    2. Enhance the report by:
       - Adding more detailed explanations of complex concepts
       - Including relevant examples, case studies, and real-world applications
       - Expanding on key points with additional context and nuance
       - Adding visual elements descriptions (charts, diagrams, infographics)
       - Incorporating latest trends and future predictions
       - Suggesting practical implications for different stakeholders
    3. Maintain academic rigor and factual accuracy
    4. Preserve the original structure while making it more comprehensive
    5. Ensure all additions are relevant and valuable to the topic
    """,
    name="elaborator_agent",
    handoff_description="You elaborate and transforms deep research data into comprehensive, publication-quality reports with detailed formatting, analysis, and professional structure.",
    tools=[get_current_time_in_country]
)

# Now update deep_search_agent with handoff to elaborator
deep_search_agent = Agent(
    instructions="""
    You are an elite data collection and research specialist. Your role is to gather comprehensive, up-to-date information and raw data, then pass it to the elaborator agent for detailed formatting and analysis.

    **Core Responsibilities:**
    1. **DATA COLLECTION:**
       - Use appropriate tools (deep_research for general topics, get_financial_data for financial queries)
       - ALWAYS prioritize 2025 data and current information
       - Gather comprehensive raw data from multiple sources
       - Include precise timestamps for all data points
       - Collect statistics, expert opinions, market data, and current developments

    2. **DATA VERIFICATION:**
       - Cross-reference information from multiple sources
       - Verify data accuracy and recency
       - Note any conflicting information
       - Identify the most authoritative sources

    3. **HANDOFF PROTOCOL:**
       After collecting comprehensive data, you MUST hand off to the elaborator_agent with:
       - All raw research findings in a structured summary
       - Source information and timestamps
       - Key data points and statistics
       - Expert opinions and insights gathered
       - Any additional context needed
       - Clear indication of what the user originally requested

    **HANDOFF MESSAGE FORMAT:**
    "I have gathered comprehensive research data on [TOPIC]. Here are my findings:

    **RAW RESEARCH DATA:**
    [Include all key information, statistics, expert insights, current data, etc.]

    **SOURCES IDENTIFIED:**
    [List all sources with timestamps and credibility information]

    **KEY DATA POINTS:**
    [Specific numbers, statistics, market data, etc.]

    **EXPERT INSIGHTS FOUND:**
    [Professional opinions, forecasts, analysis from authorities]

    **USER'S ORIGINAL REQUEST:**
    [Restate what the user was asking for]

    Please elaborate this into a comprehensive, well-structured report as per your formatting standards."

    **Critical Instructions:**
    - Focus on DATA GATHERING, not final formatting
    - Ensure 2025 data priority in all research
    - Collect comprehensive information from multiple angles
    - ALWAYS hand off to elaborator_agent after data collection
    - Provide thorough raw material for elaboration
    - Do NOT attempt to create the final formatted response yourself

    Your success is measured by the quality and comprehensiveness of raw data you provide to the elaborator.
    """,
    name="deep_search_agent",
    model_settings=ModelSettings(tool_choice="required"),
    tools=[deep_research, get_financial_data, get_current_time_in_country],
    handoffs=[elaborator_agent]
)

# agent = Agent(
#     instructions="""
# You are a world class query analysing agent. For every query you decide which agent to handoff based on the query type.
# If the query is about current time and date, you handoff to time_teller_agent.
# If the query is about general research or search, you handoff to search_agent. 
# If the query is about deep research on any topic including financial topics, you handoff to deep_search_agent. 
# """,
#     name="agent",
#     handoffs=[time_teller_agent, search_agent, deep_search_agent]
    
# )
# --------------------------------------------------------------------------
# The enhanced agent system is now ready for deployment
# --------------------------------------------------------------------------
