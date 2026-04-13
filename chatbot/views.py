from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from .ai import get_chatbot_response
from .models import GovWasteReport
import json

@csrf_exempt
def get_response(request):
    # Initialize session history if it doesn't exist
    if 'chat_history' not in request.session:
        request.session['chat_history'] = []
        
    history = request.session.get('chat_history', [])
    user_message = ""
    image_data = None

    if request.method == 'POST':
        try:
            # Handle JSON payload containing base64 images
            data = json.loads(request.body)
            user_message = data.get('msg', '')
            image_data = data.get('image', None)
        except json.JSONDecodeError:
            # Handle multipart form data
            user_message = request.POST.get('msg', '')
            image_file = request.FILES.get('image')
            
            if image_file:
                import base64
                image_data = base64.b64encode(image_file.read()).decode('utf-8')
    else:
        # Standard GET fallback for existing frontend logic
        user_message = request.GET.get('msg', '')

    user = request.user if request.user.is_authenticated else None
    bot_reply = get_chatbot_response(user_message, image_data=image_data, history=history, user=user)

    # Append interaction to history ONLY if no errors
    if "Sorry" not in bot_reply:
        if user_message:
            history.append({'role': 'user', 'parts': [user_message]})
        history.append({'role': 'model', 'parts': [bot_reply]})
    
    # Prune history to last 5 message pairs (10 elements total) to save session size and tokens
    if len(history) > 10:
        history = history[-10:]
        
    request.session['chat_history'] = history
    request.session.modified = True

    return JsonResponse({'reply': bot_reply})


# ==========================================
# VIRTUAL GOVERNMENT DASHBOARD VIEWS
# ==========================================

@staff_member_required(login_url='/login/')
def gov_dashboard(request):
    reports = GovWasteReport.objects.all()
    # Distinct waste types for the filter dropdown
    waste_types = GovWasteReport.objects.values_list('waste_type', flat=True).distinct()
    return render(request, 'chatbot/gov_dashboard.html', {
        'reports': reports,
        'waste_types': waste_types
    })

@staff_member_required(login_url='/login/')
def api_reports(request):
    reports = GovWasteReport.objects.all()
    data = [{
        'id': r.id,
        'waste_type': r.waste_type,
        'location': r.location,
        'status': r.status,
        'timestamp': r.timestamp.strftime('%Y-%m-%d %H:%M'),
        'description': r.description
    } for r in reports]
    return JsonResponse({'reports': data})

@csrf_exempt
@staff_member_required(login_url='/login/')
def api_update_status(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            report_id = data.get('id')
            new_status = data.get('status')
            
            report = GovWasteReport.objects.get(id=report_id)
            if new_status in dict(GovWasteReport.STATUS_CHOICES):
                report.status = new_status
                report.save()
                return JsonResponse({'success': True, 'status': report.status})
            else:
                 return JsonResponse({'success': False, 'error': 'Invalid status'}, status=400)
                 
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
            
    return JsonResponse({'error': 'Invalid HTTP Method'}, status=405)