--Pruebas de fallo CHECK

-- PRUEBA 1: chk_ruta_cantidad
-- Regla: cantidad <= 30
INSERT INTO ruta (n_ruta, provincia, cantidad, n_muestras, fecha, semana)
VALUES ('9999001','Arequipa',31,10,'2026-12-01',49);

-- PRUEBA 2: chk_ruta_semana
-- Regla: semana BETWEEN 1 AND 53
INSERT INTO ruta (n_ruta, provincia, cantidad, n_muestras, fecha, semana)
VALUES ('9999002','Arequipa',20,10,'2026-12-01',54);

-- PRUEBA 3: chk_vehiculo_tipo
-- Regla: Camioneta, Moto o Combi
INSERT INTO vehiculo (placa, n_ruta, tipo_de_vehiculo, nombre, KM - >> 'k__inicial', KM - >> 'k__final')
VALUES ('ZZZ999','0204031','Tractor','Vehiculo de prueba',1000,1100);

-- PRUEBA 4: chk_trabajo_control
-- Regla: Quimico, Biologico o Cultural
UPDATE trabajo_diario
SET tipo_de_control='Industrial'
WHERE auxiliar_encargado=100003;

-- PRUEBA 5: chk_trampas_tipo
-- Regla: JT o ML
INSERT INTO trampas (Cd_trampa, n_ruta, clase ->> 'tipo_trampa', clase ->> 'Estado', codigo_inspector)
VALUES ('999999901','0204031','XX','B',100001);

-- PRUEBA 6: chk_trampas_estado
-- Regla: B, M, R, C o S
INSERT INTO trampas (Cd_trampa, n_ruta, clase ->> 'tipo_trampa', clase ->> 'Estado', codigo_inspector)
VALUES ('999999902','0204031','JT','X',100001);

-- PRUEBA 7: chk_rom_procedencia
-- Regla: Planta o Suelo
INSERT INTO registro_oficial_muestras (n_ruta, codigo_auxiliar, n_muestra, fecha, fruta ->> 'Procedencia', fruta ->> 'Especie', fruta ->> 'Cultivar')
VALUES ('0204031',100003,99,'2026-12-01','Animal','Palta','Fuerte');

-- PRUEBA 8: chk_equipo_tipo
-- Regla: Mochila fumigadora o Motosierra
INSERT INTO solicitud_equipo (codigo_equipo, tipo_equipo)
VALUES ('9999', 'Taladro');
