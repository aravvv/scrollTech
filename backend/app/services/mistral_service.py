import os
import json
import pandas as pd
from typing import List, Dict, Any
from mistralai.client import MistralClient
from mistralai.models.chat_completion import ChatMessage
from datetime import datetime

class MistralService:
    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY environment variable is required")
        
        self.client = MistralClient(api_key=self.api_key)
        self.model = "mistral-large-latest"  # Using the latest Mistral model
        
        # Load AI niches for context
        self.ai_niches = self._load_ai_niches()
    
    def _load_ai_niches(self) -> List[Dict[str, str]]:
        """Load AI niches from CSV for context in prompts"""
        try:
            niches_path = os.path.join(os.path.dirname(__file__), "../../../config/ai_niches.csv")
            df = pd.read_csv(niches_path)
            return df.to_dict('records')
        except Exception as e:
            print(f"Warning: Could not load AI niches: {e}")
            return []
    
    def analyze_tech_news(self, title: str, content: str, source: str) -> Dict[str, Any]:
        """
        Analyze tech news and generate integration possibilities
        """
        niches_context = "\n".join([f"- {niche['Category']}: {niche['Subcategory']}" for niche in self.ai_niches[:20]])
        
        prompt = f"""
You are an AI that specializes in identifying technology opportunities and integration possibilities. 

Given this tech news article, I want you to:

1. Analyze the technology/project/advancement described
2. Generate 3-5 creative integration possibilities that push the capabilities to maximum potential
3. Identify relevant AI niches that this connects to
4. Score the opportunity potential (1-10)
5. Provide a brief technical analysis

Article Details:
Title: {title}
Source: {source}
Content: {content[:2000]}...

Available AI Niches for reference:
{niches_context}

Please respond in the following JSON format:
{{
    "tech_analysis": "Brief technical analysis of the advancement",
    "integration_possibilities": [
        {{
            "title": "Integration possibility title",
            "description": "Detailed description of how this can be integrated and scaled",
            "potential_impact": "What impact this could have",
            "implementation_complexity": "low/medium/high"
        }}
    ],
    "relevant_niches": ["Niche1", "Niche2"],
    "opportunity_score": 8,
    "key_technologies": ["tech1", "tech2"],
    "market_potential": "Description of market potential"
}}

Focus on being creative and forward-thinking. Think about how this technology could be combined with other emerging technologies, scaled across industries, or used to solve unexpected problems.
"""

        try:
            messages = [
                ChatMessage(role="user", content=prompt)
            ]
            
            response = self.client.chat(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1500
            )
            
            # Parse the response
            response_text = response.choices[0].message.content
            
            # Try to extract JSON from the response
            try:
                # Find JSON block in the response
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    result = json.loads(json_str)
                else:
                    # Fallback if JSON parsing fails
                    result = self._create_fallback_analysis(title, content)
                
            except json.JSONDecodeError:
                result = self._create_fallback_analysis(title, content)
            
            return result
            
        except Exception as e:
            print(f"Error in Mistral API call: {e}")
            return self._create_fallback_analysis(title, content)
    
    def generate_work_prompt(self, news_title: str, selected_possibility: str, tech_analysis: str) -> str:
        """
        Generate a detailed prompt for the LLM when user clicks 'Start Working On It'
        """
        prompt_template = f"""
# Project Brief: Implementing {selected_possibility}

## Context
Based on the recent tech advancement: "{news_title}"

## Technical Background
{tech_analysis}

## Selected Integration Opportunity
{selected_possibility}

## Your Task
You are now tasked with building/implementing this integration possibility. Please provide:

1. **Technical Architecture**: Detailed system design and architecture
2. **Implementation Roadmap**: Step-by-step development plan with timelines
3. **Technology Stack**: Recommended technologies, frameworks, and tools
4. **Key Challenges**: Potential technical and business challenges to address
5. **MVP Scope**: What would a minimum viable product look like?
6. **Scaling Strategy**: How to scale this solution effectively
7. **Resource Requirements**: Team, budget, and time estimates
8. **Success Metrics**: How to measure success and adoption
9. **Risk Assessment**: Technical and market risks with mitigation strategies
10. **Next Steps**: Immediate actionable steps to begin development

Please be specific, actionable, and consider both technical feasibility and market viability. Include code snippets, API suggestions, or architectural diagrams where relevant.

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        return prompt_template
    
    def _create_fallback_analysis(self, title: str, content: str) -> Dict[str, Any]:
        """Create a fallback analysis if Mistral API fails"""
        return {
            "tech_analysis": f"Analysis of {title} - Unable to process with AI at this time.",
            "integration_possibilities": [
                {
                    "title": "Direct Implementation",
                    "description": "Implement this technology directly in existing systems",
                    "potential_impact": "Moderate improvement to current workflows",
                    "implementation_complexity": "medium"
                },
                {
                    "title": "Enhanced Integration",
                    "description": "Combine with existing AI/ML tools for enhanced capabilities",
                    "potential_impact": "Significant enhancement to current capabilities",
                    "implementation_complexity": "high"
                }
            ],
            "relevant_niches": ["General AI", "Technology Integration"],
            "opportunity_score": 6,
            "key_technologies": ["API Integration", "Web Development"],
            "market_potential": "Standard market potential for tech integration"
        }
