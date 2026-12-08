--Pruebas de fallo UNIQUE

-- PRUEBA 1: uk_tecnico_v_placa
-- Duplicar placa DHF128
INSERT INTO tecnico_vigilancia (codigo_t_v, placa)
VALUES (100006,'DHF128');

-- PRUEBA 2: uk_tecnico_c_placa
-- Duplicar placa JDK329
INSERT INTO tecnico_cin (codigo_t_c, analista, placa)
VALUES (100006,100000,'JDK329');

-- PRUEBA 3: uk_auxiliar_placa
-- Duplicar placa DHE695
INSERT INTO auxiliar (codigo_auxiliar, analista, tecnico_cin, placa)
VALUES (100008,100000,100007,'DHE695');
