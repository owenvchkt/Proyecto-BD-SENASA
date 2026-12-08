BEGIN;

-- En bases existentes, resolver primero las placas sin ficha en vehiculo.
-- Se conservan las asignaciones y las placas NULL del personal auxiliar.
ALTER TABLE tecnico_cin
    ADD CONSTRAINT fk_tecnico_cin_vehiculo FOREIGN KEY (placa) REFERENCES vehiculo(placa);

ALTER TABLE tecnico_vigilancia
    ADD CONSTRAINT fk_tecnico_vigilancia_vehiculo FOREIGN KEY (placa) REFERENCES vehiculo(placa);

ALTER TABLE auxiliar
    ADD CONSTRAINT fk_auxiliar_vehiculo FOREIGN KEY (placa) REFERENCES vehiculo(placa);

COMMIT;
