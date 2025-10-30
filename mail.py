import base64, pickle, os
from email.mime.text import MIMEText
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from pydantic import BaseModel

SCOPES = ['https://www.googleapis.com/auth/gmail.send']
creds_path = os.path.join(os.path.dirname(__file__), "credentials.json")

class EmailRequest(BaseModel):
    destinatario: str
    asunto: str
    cuerpo: str

def autenticar_gmail():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    return build('gmail', 'v1', credentials=creds)

def crear_mensaje(destinatario, asunto, cuerpo):
    mensaje = MIMEText(cuerpo)
    mensaje['to'] = destinatario
    mensaje['subject'] = asunto
    return {'raw': base64.urlsafe_b64encode(mensaje.as_bytes()).decode()}

def enviar_correo(email: EmailRequest):
    service = autenticar_gmail()
    mensaje = crear_mensaje(email.destinatario, email.asunto, email.cuerpo)
    service.users().messages().send(userId="me", body=mensaje).execute()
