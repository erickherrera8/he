from pydantic import BaseModel, EmailStr, constr

class OrdenPago(BaseModel):
    cedula: constr(min_length=10, max_length=10)  
    cliente: str
    correo: EmailStr
    mes: str
    monto: float
    notificado: bool = False
