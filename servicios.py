from datetime import datetime, timezone
from supabase import create_client, Client
from modelos import Institucion, Supervisor, Agente, Turno, Incidencia

class SupabaseService:
    def __init__(self):
        # Conexión directa a la base de datos Supabase
        self.url: str = "https://wuoiclwvqsptlxrgzaki.supabase.co"
        self.key: str = "sb_publishable_fzgr3wmV7y7H89PvyPak7Q_cF1mOUM5"
        self.client: Client = create_client(self.url, self.key)

    # --- INSTITUCIONES ---
    def crear_institucion(self, inst: Institucion):
        return self.client.table("instituciones").insert(inst.to_dict()).execute()

    def listar_instituciones(self):
        return self.client.table("instituciones").select("*").execute().data

    # --- SUPERVISORES ---
    def crear_supervisor(self, sup: Supervisor):
        return self.client.table("supervisores").insert(sup.to_dict()).execute()

    def listar_supervisores(self):
        return self.client.table("supervisores").select("*").execute().data

    # --- AGENTES ---
    def crear_agente(self, agente: Agente):
        return self.client.table("agentes").insert(agente.to_dict()).execute()

    def listar_agentes(self):
        return self.client.table("agentes").select(
            "*, instituciones(nombre), supervisores(nombre_completo)"
        ).execute().data

    # --- TURNOS ---
    def registrar_entrada(self, turno: Turno):
        return self.client.table("turnos").insert(turno.to_dict()).execute()

    def registrar_salida(self, turno_id: str, observaciones: str):
        ahora = datetime.now(timezone.utc).isoformat()
        return self.client.table("turnos").update({
            "hora_salida": ahora,
            "observaciones": observaciones
        }).eq("id", turno_id).execute()

    def obtener_turnos_activos(self):
        return self.client.table("turnos").select(
            "*, agentes(nombre_completo, dni), instituciones(nombre)"
        ).is_("hora_salida", "null").execute().data

    def listar_todos_turnos(self):
        return self.client.table("turnos").select(
            "*, agentes(nombre_completo), instituciones(nombre)"
        ).order("hora_entrada", desc=True).execute().data

    # --- INCIDENCIAS ---
    def registrar_incidencia(self, inc: Incidencia):
        return self.client.table("incidencias").insert(inc.to_dict()).execute()

    def listar_incidencias(self):
        return self.client.table("incidencias").select(
            "*, agentes(nombre_completo), turnos(instituciones(nombre))"
        ).order("fecha_hora", desc=True).execute().data
