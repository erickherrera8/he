from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import OrdenPago
from typing import List
from mail import enviar_correo, EmailRequest

app = FastAPI(title="Sistema de Pagos - Escuela San Pablo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db_ordenes: List[OrdenPago] = []

@app.post("/ordenes/", response_model=OrdenPago)
async def crear_orden(orden: OrdenPago):
    for o in db_ordenes:
        if o.cedula == orden.cedula:
            raise HTTPException(status_code=400, detail="Cédula ya registrada")
    db_ordenes.append(orden)
    return orden

@app.get("/ordenes/", response_model=List[OrdenPago])
async def listar_ordenes():
    return db_ordenes

@app.get("/ordenes/{cedula}", response_model=OrdenPago)
async def obtener_orden(cedula: str):
    for orden in db_ordenes:
        if orden.cedula == cedula:
            return orden
    raise HTTPException(status_code=404, detail="Orden no encontrada")

@app.put("/ordenes/{cedula}", response_model=OrdenPago)
async def actualizar_orden(cedula: str, orden_actualizada: OrdenPago):
    for i, orden in enumerate(db_ordenes):
        if orden.cedula == cedula:
            db_ordenes[i] = orden_actualizada
            return orden_actualizada
    raise HTTPException(status_code=404, detail="Orden no encontrada")

@app.delete("/ordenes/{cedula}")
async def eliminar_orden(cedula: str):
    for i, orden in enumerate(db_ordenes):
        if orden.cedula == cedula:
            db_ordenes.pop(i)
            return {"mensaje": f"Orden con cédula {cedula} eliminada correctamente"}
    raise HTTPException(status_code=404, detail="Orden no encontrada")

@app.post("/notificar_pago/")
async def notificar_pago(cedula: str):
    for orden in db_ordenes:
        if orden.cedula == cedula:
            if orden.notificado:
                raise HTTPException(status_code=400, detail="Ya fue notificado")

            email = EmailRequest(
                destinatario=orden.correo,
                asunto=f"Recordatorio de pago - {orden.mes}",
                cuerpo=f"Estimad@ {orden.cliente},\n\nLe recordamos que el pago del mes de {orden.mes} está pendiente.\n\nGracias,\nEscuela de Deportes San Pablo."
            )
            enviar_correo(email)
            orden.notificado = True
            return {"mensaje": f"Correo enviado a {orden.correo}"}

    raise HTTPException(status_code=404, detail="Orden no encontrada")
