AUTOMAÇÃO 2 — RECUPERAÇÃO/CORREÇÃO DE CAMPOS FIREBIRD
=====================================================

FINALIDADE
----------
Executar uma rotina controlada de recuperação/correção de valores em campos
de uma tabela Firebird.

ATENÇÃO
-------
Este código é uma reconstrução funcional baseada na finalidade do script
mencionado anteriormente. Os nomes da tabela e dos campos devem ser adaptados
ao banco real.

IMPORTANTE
----------
Sempre faça backup antes de executar UPDATE em produção.

CÓDIGO — SQL
------------

-- ============================================================
-- 1. Criar uma tabela temporária para armazenar os valores
--    antes da alteração.
-- ============================================================

CREATE TABLE TMP_RECUPERACAO (
    ID_REGISTRO INTEGER NOT NULL,
    VALOR_ANTIGO VARCHAR(255),
    VALOR_RECUPERADO VARCHAR(255)
);

COMMIT;


-- ============================================================
-- 2. Localizar registros com o campo inconsistente.
--    ADAPTE os nomes conforme sua estrutura.
-- ============================================================

INSERT INTO TMP_RECUPERACAO (
    ID_REGISTRO,
    VALOR_ANTIGO,
    VALOR_RECUPERADO
)
SELECT
    ID,
    CAMPO_ORIGINAL,
    CAMPO_BACKUP
FROM MINHA_TABELA
WHERE CAMPO_ORIGINAL IS NULL
  AND CAMPO_BACKUP IS NOT NULL;

COMMIT;


-- ============================================================
-- 3. Atualizar o campo utilizando o valor recuperado.
-- ============================================================

UPDATE MINHA_TABELA T
SET T.CAMPO_ORIGINAL = (
    SELECT R.VALOR_RECUPERADO
    FROM TMP_RECUPERACAO R
    WHERE R.ID_REGISTRO = T.ID
)
WHERE EXISTS (
    SELECT 1
    FROM TMP_RECUPERACAO R
    WHERE R.ID_REGISTRO = T.ID
);

COMMIT;


-- ============================================================
-- 4. Conferência dos registros recuperados.
-- ============================================================

SELECT
    ID_REGISTRO,
    VALOR_ANTIGO,
    VALOR_RECUPERADO
FROM TMP_RECUPERACAO
ORDER BY ID_REGISTRO;


-- ============================================================
-- 5. Limpeza da tabela temporária.
-- ============================================================

DROP TABLE TMP_RECUPERACAO;

COMMIT;
