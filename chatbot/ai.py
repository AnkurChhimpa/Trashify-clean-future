# chatbot/ai.py - Conversational OpenAI Assistant
import openai
from django.conf import settings
import json
from .models import GovWasteReport

def get_chatbot_response(message, image_data=None, history=None, user=None):
    try:
        api_key = getattr(settings, 'OPENAI_API_KEY', '')
        if not api_key:
            return "⚠️ OpenAI API key is missing. Please check your .env file."
        
        client = openai.OpenAI(api_key=api_key)
        
        system_prompt = "You are an intelligent AI assistant. You can answer any general question, but specialize in waste management and recycling."

        messages = [{"role": "system", "content": system_prompt}]
        
        if history:
            for h in history[-8:]:  # Keep last 4 turns contextualized
                role = "assistant" if h.get("role") == "model" else "user"
                parts = h.get("parts", [])
                if parts:
                    messages.append({"role": role, "content": parts[0]})
                    
        current_content = []
        if message:
            current_content.append({"type": "text", "text": message})
        else:
            current_content.append({"type": "text", "text": "Hello"})
            
        if image_data:
            if ',' in image_data:
                b64_string = image_data.split(',')[1]
            else:
                b64_string = image_data
                
            full_b64_uri = f"data:image/jpeg;base64,{b64_string}"
                
            current_content.append({
                "type": "image_url",
                "image_url": {
                    "url": full_b64_uri
                }
            })
            
            # Explicit instruction appended to ensure the JSON model strictly formats
            current_content.append({
                "type": "text", 
                "text": "\nAnalyze the assigned image. Determine the waste category (choose exactly one: plastic, metal, paper, organic, electronic, hazardous, construction, other) and provide an explanation and disposal suggestions. You MUST output this strictly as a single JSON object matching the format: {\"category\": \"<waste category string>\", \"reply\": \"<your explanation and disposal string>\"}."
            })
            
            messages.append({"role": "user", "content": current_content})
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                response_format={ "type": "json_object" }
            )
            
            try:
                raw_json = response.choices[0].message.content
                data = json.loads(raw_json)
                
                reply = data.get('reply', 'I analyzed the image.')
                category = data.get('category', 'other')
                
                GovWasteReport.objects.create(
                    image=b64_string, 
                    waste_type=category,
                    description=reply,
                    reported_by=user
                )
                return reply
                
            except Exception as json_err:
                print("JSON Structure mapping failure:", json_err)
                return response.choices[0].message.content

        messages.append({"role": "user", "content": current_content})
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        return response.choices[0].message.content

    except Exception as e:
        error_msg = str(e)
        print("ChatGPT Logic Error:", error_msg)
        return "Sorry, I'm having trouble right now."