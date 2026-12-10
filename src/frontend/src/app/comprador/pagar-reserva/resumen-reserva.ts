/**
 * Datos de la reserva que la pantalla de pago recibe en el estado de navegación. Los entrega la
 * pantalla de reserva (T-06-19) con los valores que devolvió la API; aquí solo se muestran.
 */
export interface ResumenReserva {
  monto: number;
  /** Fecha y hora en formato ISO 8601, como la envía la API. */
  venceEn: string;
  /** El SIA no verificó al comprador y se cobra la tarifa general (EAC-06). */
  avisoTarifaGeneral: boolean;
}

export function leerResumenReserva(estado: unknown): ResumenReserva | null {
  const datos = estado as Partial<ResumenReserva> | null;
  if (typeof datos?.monto !== 'number' || typeof datos.venceEn !== 'string') {
    return null;
  }
  return {
    monto: datos.monto,
    venceEn: datos.venceEn,
    avisoTarifaGeneral: datos.avisoTarifaGeneral === true,
  };
}
