from django.shortcuts import render, redirect
from django.http import HttpResponse, Http404
from django.contrib import messages
import os
from datetime import date

from .models import UserAccount, UploadedDocument
from . import rag_engine

def index(request):
    return render(request, 'index.html', {})

def UserLogin(request):
    return render(request, 'UserLogin.html', {})

def Register(request):
    return render(request, 'Register.html', {})

def Aboutus(request):
    return render(request, 'Aboutus.html', {})

def Contactus(request):
    name = "Ameerpet"
    output = f'<iframe width="625" height="350" frameborder="0" scrolling="no" marginheight="0" marginwidth="0" src="https://maps.google.com/maps?q={name}&amp;ie=UTF8&amp;&amp;output=embed"></iframe><br/>'
    return render(request, 'Contactus.html', {'data1': output})

def RegisterAction(request):
    if request.method == 'POST':
        username = request.POST.get('t1', '').strip()
        password = request.POST.get('t2', '').strip()
        contact = request.POST.get('t3', '').strip()
        email = request.POST.get('t4', '').strip()
        address = request.POST.get('t5', '').strip()

        if not username or not password:
            return render(request, 'Register.html', {'data': '<font size="3" color="red">Username and password are required.</font>'})

        if UserAccount.objects.filter(username=username).exists():
            status = "Username already exists"
            color = "red"
        else:
            UserAccount.objects.create(
                username=username,
                password=password,
                contact_no=contact,
                email=email,
                address=address
            )
            status = "Signup process completed successfully"
            color = "blue"

        return render(request, 'Register.html', {'data': f'<font size="3" color="{color}">{status}</font>'})
    return redirect('Register')

def UserLoginAction(request):
    if request.method == 'POST':
        username = request.POST.get('t1', '').strip()
        password = request.POST.get('t2', '').strip()

        user = UserAccount.objects.filter(username=username, password=password).first()
        if user:
            request.session['username'] = username
            return render(request, 'UserScreen.html', {'data': f'Welcome {username}!'})
        else:
            return render(request, 'UserLogin.html', {'data': 'Login failed. Invalid credentials.'})
    return redirect('UserLogin')

def UploadDocument(request):
    return render(request, 'UploadDocument.html', {})

def UploadDocumentAction(request):
    if request.method == 'POST':
        username = request.session.get('username', 'Guest')
        if 't1' not in request.FILES:
            return render(request, 'UploadDocument.html', {'data': '<font size="3" color="red">Please select a document to upload.</font>'})

        file_obj = request.FILES['t1']
        fname = file_obj.name

        save_dir = os.path.join("RagApp", "static", "files")
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, fname)

        with open(file_path, "wb") as f:
            for chunk in file_obj.chunks():
                f.write(chunk)

        # Save record in Django ORM DB
        UploadedDocument.objects.create(
            username=username,
            document_name=fname,
            file_path=file_path
        )

        # Re-index all documents in FAISS vector store
        try:
            index, metadata = rag_engine.index_all_documents()
            chunk_count = len(metadata)
            status = f"Document '{fname}' successfully uploaded and indexed ({chunk_count} vector chunks generated)."
            color = "blue"
        except Exception as e:
            status = f"Document saved, but indexing failed: {e}"
            color = "red"

        return render(request, 'UploadDocument.html', {'data': f'<font size="3" color="{color}">{status}</font>'})
    return redirect('UploadDocument')

def Retrieval(request):
    return render(request, 'Retrieval.html', {})

def RetrievalAction(request):
    if request.method == 'POST':
        query = request.POST.get('t1', '').strip()
        if not query:
            return render(request, 'UserScreen.html', {'data': 'Please enter a search query.'})

        doc_results, chunk_results = rag_engine.search_documents(query, top_k=5)

        if not doc_results:
            result = "<br/><div align='center'><font size=4 color=red>No matching documents found in vector store.</font></div><br/>"
        else:
            result = "<h3>Top Matching Documents (Vector Similarity Search)</h3>"
            result += "<table border=1 align=center width='80%' cellpadding='8' style='border-collapse:collapse;'>"
            result += "<tr bgcolor='#f2f2f2'><th>Document Name</th><th>Relevance Score</th><th>Best Matching Chunk Snippet</th><th>Action</th></tr>"

            for doc in doc_results:
                fname = doc['filename']
                score = doc['score']
                snippet = doc['best_chunk']
                if len(snippet) > 150:
                    snippet = snippet[:150] + "..."

                result += f"<tr>"
                result += f"<td><b>{fname}</b></td>"
                result += f"<td><font color='green'><b>{score}%</b></font></td>"
                result += f"<td><font size=2>{snippet}</font></td>"
                result += f"<td><a href='DownloadFile?name={fname}' style='color:blue;'>Download File</a></td>"
                result += f"</tr>"

            result += "</table><br/><br/>"

        return render(request, 'UserScreen.html', {'data': result})
    return redirect('Retrieval')

def Generation(request):
    return render(request, 'Generation.html', {})

def GenerationAction(request):
    if request.method == 'POST':
        query = request.POST.get('t1', '').strip()
        if not query:
            return render(request, 'Generation.html', {'data': '<font color="red">Please enter a question for text generation.</font>'})

        res = rag_engine.generate_rag_answer(query)

        answer = res['answer']
        confidence = res['confidence']
        context_text = res['context']
        sources = ", ".join(res['sources']) if res['sources'] else "None"

        # Format clean, rich output
        html_out = f"""
        <div style="background-color: #f9f9f9; border: 1px solid #ddd; padding: 20px; border-radius: 8px; text-align: left; margin: 20px auto; max-width: 800px;">
            <h3 style="color: #2c3e50; margin-top:0;">Question:</h3>
            <p style="font-size: 16px; color: #34495e;"><b>{query}</b></p>
            
            <h3 style="color: #27ae60;">RAG Generated Answer:</h3>
            <p style="font-size: 18px; color: #111; background: #eef9f1; padding: 12px; border-left: 5px solid #27ae60; border-radius: 4px;">
                <b>{answer}</b>
            </p>

            <p><b>Model Confidence Score:</b> <span style="color:#2980b9;">{confidence}%</span></p>
            <p><b>Source Document(s):</b> <span style="color:#8e44ad;">{sources}</span></p>

            <details>
                <summary style="cursor: pointer; color: #2980b9; font-weight: bold; margin-top: 10px;">
                    View Retrieved Document Context Chunks Used
                </summary>
                <pre style="background: #272822; color: #f8f8f2; padding: 12px; border-radius: 5px; white-space: pre-wrap; font-size: 13px; margin-top: 10px;">{context_text}</pre>
            </details>
        </div>
        """

        return render(request, 'Generation.html', {'data': html_out})
    return redirect('Generation')

def DownloadFile(request):
    name = request.GET.get('name', '')
    if not name:
        raise Http404("File not specified")

    file_path = os.path.join("RagApp", "static", "files", name)
    if not os.path.exists(file_path):
        raise Http404("File does not exist")

    with open(file_path, "rb") as f:
        data = f.read()

    response = HttpResponse(data, content_type='application/octet-stream')
    response['Content-Disposition'] = f'attachment; filename="{name}"'
    return response
