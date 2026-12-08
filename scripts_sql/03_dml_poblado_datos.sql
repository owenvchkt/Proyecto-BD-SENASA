-- Trabajador
INSERT INTO Trabajador (Reponsable_de_zona, Zona, telefono) VALUES 
    ('Juan Carlos','Uchumayo',987123574),
    ('Pepe casas','Tambo',923450765),
    ('Maria alvarado','Arequipa',921047394),
    ('Pedro samuel','Santa rita',904653833),
    ('Orlando toledo','Joya antigua',940673622),
    ('Luis Fernandez','Cural',987654321), 
    ('Ana Gomez','Vitor',912345678), 
    ('Carlos Ruiz','Siguas',998877665),
    ('Luis Perez','Majes (I)',954321876),
    ('Carmen Rojas','Camana',965412398),
    ('Jorge Diaz','Yauca',978564123),
    ('Rosa Silva','Vitor',932145876),
    ('Raul Castro','Ocoña',945612378),
    ('Hugo Blanco','Viraco',987456123),
    ('Ines Ramos','Colca',912365478),
    ('Jose Lira','Tambo',963258741),
    ('Paco Mora','Cural',974125896),
    ('Luz Tapia','Siguas',985214763),
    ('Tito Ruiz','Yuramayo',996325874),
    ('Gema Paz','Chapa',914785236);

-- Analista
INSERT INTO Analista (codigo_analista, ROMF)
    SELECT codigo, 'Amadeo Arellano' FROM Trabajador WHERE Reponsable_de_zona ='Juan Carlos'
    UNION ALL
    SELECT codigo, 'Beto Caceres' FROM Trabajador WHERE Reponsable_de_zona ='Luis Perez'
    UNION ALL
    SELECT codigo, 'Cesar Luna' FROM Trabajador WHERE Reponsable_de_zona ='Carmen Rojas'
    UNION ALL
    SELECT codigo, 'Diana Rios' FROM Trabajador WHERE Reponsable_de_zona ='Jorge Diaz'
    UNION ALL
    SELECT codigo, 'Elena Vargas' FROM Trabajador WHERE Reponsable_de_zona ='Rosa Silva';

-- Tecnico de vigilancia
INSERT INTO tecnico_vigilancia (codigo_t_v, placa)
    SELECT codigo, 'DHF128' FROM Trabajador WHERE Reponsable_de_zona ='Pepe casas'
    UNION ALL
    SELECT codigo, 'BJW102' FROM Trabajador WHERE Reponsable_de_zona ='Luis Fernandez'
    UNION ALL
    SELECT codigo, 'XTY892' FROM Trabajador WHERE Reponsable_de_zona ='Raul Castro'
    UNION ALL
    SELECT codigo, 'VBN456' FROM Trabajador WHERE Reponsable_de_zona ='Hugo Blanco'
    UNION ALL
    SELECT codigo, 'MKL789' FROM Trabajador WHERE Reponsable_de_zona ='Ines Ramos';

-- Tecnico CIN
INSERT INTO tecnico_cin (codigo_t_c, analista, placa)
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Juan Carlos'),'JDK329' FROM Trabajador WHERE Reponsable_de_zona ='Maria alvarado'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Juan Carlos'),'POI963' FROM Trabajador WHERE Reponsable_de_zona ='Carlos Ruiz'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Luis Perez'),'RTY345' FROM Trabajador WHERE Reponsable_de_zona ='Jose Lira'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Carmen Rojas'),'FGH678' FROM Trabajador WHERE Reponsable_de_zona ='Paco Mora'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Jorge Diaz'),'CVB901' FROM Trabajador WHERE Reponsable_de_zona ='Luz Tapia';
    
-- Auxiliar
INSERT INTO auxiliar (codigo_auxiliar, analista, tecnico_cin, placa)
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Juan Carlos'),(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Maria alvarado'),NULL FROM Trabajador WHERE Reponsable_de_zona ='Pedro samuel'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Juan Carlos'),(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Maria alvarado'),'DHE695' FROM Trabajador WHERE Reponsable_de_zona ='Orlando toledo'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Juan Carlos'),(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Carlos Ruiz'),NULL FROM Trabajador WHERE Reponsable_de_zona ='Ana Gomez'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Luis Perez'),(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Jose Lira'),'LKP234' FROM Trabajador WHERE Reponsable_de_zona ='Tito Ruiz'
    UNION ALL
    SELECT codigo,(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Carmen Rojas'),(SELECT codigo FROM Trabajador WHERE Reponsable_de_zona ='Paco Mora'),'QWE567' FROM Trabajador WHERE Reponsable_de_zona ='Gema Paz';

-- Ruta
INSERT INTO ruta (n_ruta, provincia, cantidad, n_muestras, fecha, semana) VALUES   
    ('0204031','Arequipa',23,14,'2026-10-19',43),
    ('0117023','Islay',30,13,'2026-10-22',43),
    ('0407194','Arequipa',26,9,'2026-10-12',42),
    ('0912345','Arequipa',25,15,'2026-10-15',42),
    ('0502001','Arequipa',29,15,'2026-10-07',41),
    ('0301015','Arequipa',15,10,'2026-10-20',43),
    ('0702010','Arequipa',20,12,'2026-10-21',43),
    ('1005022','Arequipa',18,8,'2026-10-23',43);
    
-- Vehiculo
INSERT INTO vehiculo (placa, n_ruta, tipo_de_vehiculo, nombre, kilometraje_inicial, kilometraje_final) VALUES   
    ('DHF128', '0117023', 'Moto', 'Pepe casas', 34566, 34567),
    ('JDK329', '0407194', 'Combi', 'Maria alvarado', 267536, 267541),
    ('GFS466', '0204031', 'Camioneta', 'Juan Carlos', 76566, 76620),
    ('BJW102', '0301015', 'Moto', 'Luis Fernandez', 10000, 10045),
    ('ZXC741', '0702010', 'Camioneta', 'Ana Gomez', 50000, 50120),
    ('POI963', '1005022', 'Combi', 'Carlos Ruiz', 80000, 80150);
    

-- Vehículos sintéticos de la carga inicial para completar las asignaciones de personal.
-- Las rutas y los kilometrajes de estas filas son datos de demostración.
INSERT INTO vehiculo (placa, n_ruta, tipo_de_vehiculo, nombre, kilometraje_inicial, kilometraje_final) VALUES
    ('XTY892', '0117023', 'Moto', NULL, 0, 0),
    ('VBN456', '0204031', 'Moto', NULL, 0, 0),
    ('MKL789', '0502001', 'Moto', NULL, 0, 0),
    ('RTY345', '0117023', 'Moto', NULL, 0, 0),
    ('FGH678', '0301015', 'Moto', NULL, 0, 0),
    ('CVB901', '1005022', 'Moto', NULL, 0, 0),
    ('DHE695', '0502001', 'Combi', NULL, 0, 0),
    ('LKP234', '0407194', 'Combi', NULL, 0, 0),
    ('QWE567', '1005022', 'Combi', NULL, 0, 0);

-- Trabajo Diario
INSERT INTO trabajo_diario (auxiliar_encargado, tipo_de_control, n_ruta) 
    SELECT codigo,'Quimico','0912345' FROM Trabajador WHERE Reponsable_de_zona ='Pedro samuel'
    UNION ALL
    SELECT codigo,'Biologico','0502001' FROM Trabajador WHERE Reponsable_de_zona ='Orlando toledo'
    UNION ALL
    SELECT codigo,'Cultural','0702010' FROM Trabajador WHERE Reponsable_de_zona ='Ana Gomez'
    UNION ALL
    SELECT codigo,'Quimico','0407194' FROM Trabajador WHERE Reponsable_de_zona ='Tito Ruiz'
    UNION ALL
    SELECT codigo,'Biologico','1005022' FROM Trabajador WHERE Reponsable_de_zona ='Gema Paz';

-- Trampas
INSERT INTO trampas (Cd_trampa, n_ruta, tipo_trampa, estado, codigo_inspector)
    SELECT '011702301', '0117023', 'JT', 'B', codigo FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas'
    UNION ALL
    SELECT '011702302', '0117023', 'ML', 'S', codigo FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas'
    UNION ALL
    SELECT '011702303', '0117023', 'ML', 'B', codigo FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas'
    UNION ALL
    SELECT '030101501', '0301015', 'JT', 'B', codigo FROM Trabajador WHERE Reponsable_de_zona = 'Luis Fernandez'
    UNION ALL
    SELECT '030101502', '0301015', 'ML', 'M', codigo FROM Trabajador WHERE Reponsable_de_zona = 'Luis Fernandez'
    UNION ALL
    SELECT '030101503', '0301015', 'ML', 'R', codigo FROM Trabajador WHERE Reponsable_de_zona = 'Luis Fernandez';
    
-- Registro Oficial de Muestras (ROM)
INSERT INTO registro_oficial_muestras (n_ruta, codigo_auxiliar, n_muestra, fecha, procedencia, especie, cultivar)
    SELECT '0502001', codigo, 3, '2026-10-30'::DATE, 'Planta', 'Palta', 'Fuerte' FROM Trabajador WHERE Reponsable_de_zona = 'Pedro samuel'
    UNION ALL
    SELECT '0502001', codigo, 12, '2026-10-29'::DATE, 'Planta', 'Guayana', 'Hass' FROM Trabajador WHERE Reponsable_de_zona = 'Pedro samuel'
    UNION ALL
    SELECT '0912345', codigo, 2, '2026-10-29'::DATE, 'Suelo', 'Mango', 'Sutano' FROM Trabajador WHERE Reponsable_de_zona = 'Orlando toledo'
    UNION ALL
    SELECT '0912345', codigo, 5, '2026-10-28'::DATE, 'Planta', 'Chirimoya', 'Criolla' FROM Trabajador WHERE Reponsable_de_zona = 'Orlando toledo'
    UNION ALL
    SELECT '0702010', codigo, 8, '2026-10-22'::DATE, 'Planta', 'Uva', 'Italia' FROM Trabajador WHERE Reponsable_de_zona = 'Ana Gomez';

-- Registro Oficial de Trampas (ROT)
INSERT INTO registro_oficial_trampas (Cod_trampa, codigo_tecnico, fecha, exposicion, placa, kilometraje_inicial, kilometraje_final)
    SELECT '011702301JT', codigo, '2026-10-28'::DATE, 4, 'DHF128', 34563, 34566 FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas'
    UNION ALL
    SELECT '011702301ML', codigo, '2026-10-29'::DATE, 6, 'DHF128', 34566, 34567 FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas'
    UNION ALL
    SELECT '030101501JT', codigo, '2026-10-25'::DATE, 7, 'BJW102', 10000, 10020 FROM Trabajador WHERE Reponsable_de_zona = 'Luis Fernandez'
    UNION ALL
    SELECT '011702303ML', codigo, '2026-10-30'::DATE, 5, 'DHF128', 34567, 34570 FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas'
    UNION ALL
    SELECT '030101502ML', codigo, '2026-10-26'::DATE, 8, 'BJW102', 10020, 10045 FROM Trabajador WHERE Reponsable_de_zona = 'Luis Fernandez';

-- Solicitud
INSERT INTO SOLICITUD (codigo, tipo_de_solicitud, motivo_de_solicitud, tiempo_uso)
    SELECT codigo,'Vehiculo','Transporte de personal',2 FROM Trabajador WHERE Reponsable_de_zona = 'Juan Carlos'
    UNION ALL
    SELECT codigo,'Equipo','Instalacion de trampas',2 FROM Trabajador WHERE Reponsable_de_zona = 'Maria alvarado'
    UNION ALL
    SELECT codigo,'Equipo','Renovacion de trampas',3 FROM Trabajador WHERE Reponsable_de_zona = 'Carlos Ruiz'
    UNION ALL
    SELECT codigo,'Equipo','Uso en zonas alejadas',3 FROM Trabajador WHERE Reponsable_de_zona = 'Maria alvarado'
    UNION ALL
    SELECT codigo,'Vehiculo','Transporte de trampas',2 FROM Trabajador WHERE Reponsable_de_zona = 'Carlos Ruiz';

-- Solicitud Vehiculo
INSERT INTO SOLICITUD_VEHICULO (matricula, Tipo_vehiculo, id_solicitud) VALUES   
    ('GFS466','Camioneta', 100000000),
    ('NSY937','Moto', 100000004),
    ('ETX565','Combi', 100000000),
    ('DAJ310','Camioneta', 100000004),
    ('HAT528','Camioneta', 100000000);

-- Solicitud Equipo
INSERT INTO SOLICITUD_EQUIPO (codigo_equipo, tipo_equipo, id_solicitud) VALUES   
    ('3654','Mochila fumigadora', 100000001),
    ('5837','Mochila fumigadora', 100000002),
    ('9074','Motosierra', 100000003),
    ('6685','Mochila fumigadora', 100000001),
    ('1927','Motosierra', 100000002);

-- Módulo Híbrido NoSQL (JSONB) — Documentos consolidados de inspección
INSERT INTO inspecciones_jsonb (n_ruta, codigo_inspector, datos)
SELECT
    '0301015',
    codigo,
    '{
      "id_inspeccion": "INSP-2026-0048",
      "ruta": { "n_ruta": "0301015", "provincia": "Arequipa", "zona": "Cural", "semana": 43 },
      "inspector_asignado": { "codigo": 100005, "responsable_de_zona": "Luis Fernandez" },
      "vehiculo": { "placa": "BJW102", "tipo_de_vehiculo": "Moto" },
      "trampas_inspeccionadas": [
        {
          "cd_trampa": "030101501",
          "tipo_trampa": "JT",
          "estado": "B",
          "metadatos_campo": { "atrayente": "Trimedlure", "cebo_renovado": true, "capturas_mosca": 0 }
        },
        {
          "cd_trampa": "030101502",
          "tipo_trampa": "ML",
          "estado": "M",
          "metadatos_campo": { "proteina_ml": 250, "muestra_recolectada": true, "capturas_mosca": 4 }
        }
      ]
    }'::jsonb
FROM Trabajador WHERE Reponsable_de_zona = 'Luis Fernandez'
UNION ALL
SELECT
    '0117023',
    codigo,
    '{
      "id_inspeccion": "INSP-2026-0049",
      "ruta": { "n_ruta": "0117023", "provincia": "Islay", "zona": "Tambo", "semana": 43 },
      "inspector_asignado": { "codigo": 100001, "responsable_de_zona": "Pepe casas" },
      "vehiculo": { "placa": "DHF128", "tipo_de_vehiculo": "Moto" },
      "trampas_inspeccionadas": [
        {
          "cd_trampa": "011702301",
          "tipo_trampa": "JT",
          "estado": "B",
          "metadatos_campo": { "atrayente": "Trimedlure", "cebo_renovado": true, "capturas_mosca": 2 }
        }
      ]
    }'::jsonb
FROM Trabajador WHERE Reponsable_de_zona = 'Pepe casas';