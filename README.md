# Planificador de Horarios y Asignación de Recursos sin Conflictos mediante Coloración de Grafos
### *Conflict-Free Academic Timetable & Resource Scheduler via Graph Coloring*

[![CI - Verificación Formal y Cobertura](https://img.shields.io/badge/pytest-107%20passed%20%7C%20core%20coverage%2098.2%25-brightgreen)](#4-ejecución-de-pruebas-automatizadas)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Matemática Discreta I](https://img.shields.io/badge/ESPOCH-Matem%C3%A1tica%20Discreta%20I%20(PAO%203)-red)](#1-propósito-y-base-matemática-discreta)

> **Institución / Institution:** Escuela Superior Politécnica de Chimborazo (ESPOCH)  
> **Facultad / Faculty:** Facultad de Informática y Electrónica — Carrera de Software  
> **Asignatura / Course:** Matemática Discreta I (PAO 3)  
> **Docente / Instructor:** Lcda. Miriam Ávila, Mg.  
> **Grupo / Team:** Grupo 3 — Proyecto Integrador Final (Unidades 1 a 5)

---

## 🇪🇸 Versión en Español

### 1. Propósito y Base Matemática Discreta

Este sistema resuelve el problema de planificación de horarios académicos universitarios y asignación de laboratorios sin colisiones (*University Course Timetabling Problem*, UCTP), integrando de extremo a extremo cinco unidades de Matemática Discreta con un núcleo algorítmico implementado íntegramente desde cero:

1. **Lógica de Predicados, Conjuntos y Relaciones (Unidades 1 y 2):** Las incompatibilidades entre pares de asignaturas $u, v \in V$ se formalizan mediante el predicado lógico irreflexivo y simétrico:
   $$P(u, v) \iff (u \neq v) \land \Big((doc(u)=doc(v)) \lor (pao(u)=pao(v)) \lor (aula(u)=aula(v)) \lor (grp(u)\cap grp(v)\neq\emptyset)\Big)$$
2. **Teoría de Grafos y Coloración Propia de Vértices (Unidad 3):** La relación inducida por $P(u, v)$ define el grafo simple no dirigido de conflictos $G = (V, E)$ y su matriz de adyacencia booleana simétrica $A_G$. Una **$k$-coloración propia** $c: V \to \{1, \dots, k\}$ ($\forall \{u, v\} \in E,\ c(u) \neq c(v)$) particiona $V$ en $k$ **conjuntos independientes** $C_1, \dots, C_k$ libres de choques, acotando el número cromático $\chi(G)$ mediante:
   $$\max_s |V_{\text{pao}}(s)| \le \omega(G) \le \chi(G) \le k \le \Delta(G) + 1$$
   Se implementan desde cero los algoritmos **Welsh-Powell** (orden estático decreciente según $\deg_G(v)$), **DSatur de Brélaz** (selección dinámica según el grado de saturación $d_{\text{sat}}(v) = |\{c(u) \mid u \in N_G(v) \setminus U\}|$ con registro detallado de criterios de desempate) y **Bron-Kerbosch con pivoteo** para hallar el clique máximo $\omega(G)$.
3. **Estructuras Algebraicas — Grupo Abeliano Cíclico $(\mathbb{Z}_k, +_k)$ (Unidad 4):** Las $k$ franjas horarias se dotan de la suma modular $a +_k b = (a+b)\bmod k$, formando un grupo abeliano finito cuya acción biyectiva $\tau_r(x) = (((x-1) +_k r) + 1)$ rota horarios completos en tiempo $\Theta(|V|)$ preservando invariante la ausencia de colisiones.
4. **Teoría de Números — Algoritmo de Euclides y Firma Polinomial en $\mathbb{Z}_m$ (Unidad 5):** Se implementan desde cero `euclidean_gcd`, `extended_gcd`, `modular_inverse` y exponenciación binaria rápida `modular_pow` para emitir un certificado hash de integridad $H_{b,m}$ en $\mathbb{Z}_{10^9+7}$ con base coprima ($\gcd(131, 10^9+7) = 1$) sobre $A_G$ y el horario resultante.

---

### 2. Estructura Real del Repositorio

```text
planificador-horarios-grafos/
├── .github/
│   ├── workflows/ci.yml                          # Pipeline GitHub Actions (pytest + cobertura >= 70% en src/core)
│   └── PULL_REQUEST_TEMPLATE.md                  # Plantilla auditable de Pull Requests por rol
├── data/
│   ├── dataset_espoch_6_asignaturas.csv          # Ejemplo mínimo trabajado del anteproyecto (CSV)
│   ├── dataset_espoch_6_asignaturas.json         # Ejemplo mínimo trabajado del anteproyecto (JSON)
│   ├── dataset_espoch_42_asignaturas.csv         # Malla curricular Software ESPOCH PAO 1-8 (CSV)
│   ├── dataset_espoch_42_asignaturas.json        # Malla curricular Software ESPOCH PAO 1-8 (JSON)
│   └── resultados_benchmark.csv                  # Mediciones experimentales sobre 7 instancias
├── docs/
│   ├── investigacion_formativa/                  # Entregable Fase I (main.tex, logo_espoch.png, logo_fie.png)
│   └── final/                                    # Entregables Fase II (cierre documental)
│       ├── informe_final.tex                     # Fuente LaTeX del Informe Técnico Final (20-30 págs. cuerpo)
│       ├── articulo_ieee.tex                     # Fuente LaTeX del Artículo Técnico en plantilla IEEEtran
│       ├── MD1_G03_LINEA06_INFORMEFINAL.pdf      # Informe Técnico Final oficial compilado en PDF
│       ├── logo_espoch.png                       # Escudo institucional ESPOCH
│       └── logo_fie.png                          # Logotipo Facultad de Informática y Electrónica (FIE)
├── scripts/
│   └── benchmark_resultados.py                   # Protocolo reproducible de tiempos, memoria y cobertura
├── src/
│   ├── models/course.py                          # Entidades inmutables CourseEvent, ConflictDetail y P(u,v)
│   ├── core/
│   │   ├── graph.py                              # Grafo simple G=(V,E), matriz A_G y clique Bron-Kerbosch
│   │   ├── coloring.py                           # Algoritmos Welsh-Powell y DSatur con trazabilidad
│   │   ├── algebra_modular.py                    # Grupo abeliano (Z_k, +_k), Euclides y firma modular Z_m
│   │   └── verifier.py                           # Verificador formal de proposiciones y cotas cromáticas
│   ├── utils/loader.py                           # Importadores de archivos CSV y JSON
│   ├── api/app.py                                # API REST en FastAPI desacoplada del núcleo
│   └── ui/templates/index.html                   # Interfaz web interactiva con grafo SVG y rotación Z_k
├── tests/                                        # Banco automatizado de 8 módulos (107 casos en pytest)
│   ├── test_01_ejemplo_minimo_anteproyecto.py    # Contraste exacto con el cálculo manual de Fase I
│   ├── test_02_proposiciones_demostradas.py      # Pruebas nombradas por cada proposición P1 a P4
│   ├── test_03_casos_borde_y_u4_u5.py            # Casos de borde (grafo vacío, K5, C5, S3, exp 0, no coprimos)
│   ├── test_api.py                               # Pruebas de integración de endpoints FastAPI
│   ├── test_coloring_algorithms.py               # Validación base de clases independientes
│   ├── test_coverage_boost.py                    # Pruebas parametrizadas exhaustivas de U3, U4 y U5
│   ├── test_graph.py                             # Invariantes de irreflexividad, simetría y clave única
│   └── test_mathematical_properties.py           # Consistencia algebraica entre cargadores CSV y JSON
├── CONTRIBUTING.md                               # Guía de flujo Gitflow con ramas feature/* y PRs
├── pyproject.toml                                # Configuración del paquete Python y opciones de pytest
├── requirements.txt                              # Dependencias de ejecución y pruebas
└── README.md                                     # Documentación general bilingüe (Español / Inglés)
```

---

### 3. Instrucciones de Instalación y Ejecución

1. **Clonar el repositorio y activar el entorno virtual:**
   ```bash
   git clone https://github.com/FredyFlow/planificador-horarios-grafos.git
   cd planificador-horarios-grafos
   python -m venv .venv
   # En Windows (PowerShell):
   .\.venv\Scripts\Activate.ps1
   # En Linux / macOS:
   source .venv/bin/activate
   ```

2. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Iniciar la aplicación web para demostración en vivo:**
   ```bash
   uvicorn src.api.app:app --reload --port 8000
   ```
   Abrir en el navegador `http://127.0.0.1:8000` para interactuar con el grafo coloreado en SVG, alternar entre **DSatur y Welsh-Powell**, cargar el catálogo de **6 o 42 asignaturas de la ESPOCH**, aplicar rotaciones en tiempo real mediante el grupo $(\mathbb{Z}_k, +_k)$ e importar archivos `.csv` o `.json`.

---

### 4. Ejecución de Pruebas Automatizadas

Todo el banco de pruebas (107 casos automatizados en 8 módulos) se ejecuta con **un solo comando**:

```bash
pytest
```

Para ejecutar las pruebas verificando simultáneamente que la cobertura sobre el núcleo discreto (`src/core`) supere el 70% exigido (**98,2% alcanzado**, 387/394 sentencias):

```bash
pytest --cov=src/core --cov-report=term-missing --cov-fail-under=70
```

---

### 5. Contribuidores y Roles — Grupo 3

| N.º | Rol en el Equipo | Especialidad Técnica | Integrante | Correo Institucional |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Líder / Product Owner** | Coordinación ágil, datasets ESPOCH y benchmarks | **Fredy Jamphier Cárdenas Peñafiel** | `fredy.cardenas@espoch.edu.ec` |
| 2 | **Matemático / Modelador Formal** | Formalismo discreto, clique $\omega(G)$ y Unidades 4–5 | **Giovanni Isarel Gavilanes Gavilanes** | `giovanni.gavilanes@espoch.edu.ec` |
| 3 | **QA Engineer / Verificador** | Verificador formal y banco de pruebas por proposición | **Danixa Juleydi Rodas Riofrío** | `danixa.rodas@espoch.edu.ec` |
| 4 | **Desarrollador de Algoritmos** | Implementación propia de Welsh-Powell y DSatur | **Joseph Isaías Cuñas Guilcapi** | `darwin.cunias@espoch.edu.ec` |
| 5 | **Documentador / DevOps** | Informe LaTeX, Artículo IEEE, Git y pipeline CI/CD | **William Mauricio Tigasi Toaquiza** | `willia.tigasi@espoch.edu.ec` |
| 6 | **Desarrollador Full Stack / UI** | API FastAPI y visualización interactiva SVG | **Geomayra Alexandra Vilca Vilca** | `geomayra.vilca@espoch.edu.ec` |

---
---

## 🇬🇧 English Version

### 1. Project Purpose & Discrete Mathematics Foundation

This software solves the *University Course Timetabling Problem (UCTP)* for the Software Engineering program at ESPOCH by integrating five core units of Discrete Mathematics from scratch in Python 3:

- **Predicate Logic & Relations (Units 1–2):** Pairwise course collisions (shared professor, single-cohort PAO semester, specialized laboratory, or overlapping student groups) are formalized through an irreflexive, symmetric predicate $P(u, v)$.
- **Graph Theory & Vertex Coloring (Unit 3):** $P(u, v)$ induces an undirected simple conflict graph $G = (V, E)$ and adjacency matrix $A_G$. Both **Welsh-Powell** and **Brélaz's DSatur** ($d_{\text{sat}}(v) = |\{c(u) \mid u \in N_G(v) \setminus U\}|$) are implemented from scratch alongside **pivoted Bron-Kerbosch** ($\omega(G)$) to partition $V$ into independent time-slot classes $C_1, \dots, C_k$ satisfying $\omega(G) \le \chi(G) \le k \le \Delta(G) + 1$.
- **Algebraic Structures — Cyclic Abelian Group $(\mathbb{Z}_k, +_k)$ (Unit 4):** Time-slot labels are equipped with addition modulo $k$; the group action $\tau_r(x) = (((x-1) +_k r) + 1)$ rotates entire schedules in $\Theta(|V|)$ time while preserving proper coloring and class independence.
- **Number Theory — Euclidean Algorithm & Modular Integrity in $\mathbb{Z}_m$ (Unit 5):** From-scratch `euclidean_gcd`, `extended_gcd`, `modular_inverse`, and binary `modular_pow` generate polynomial integrity signatures in $\mathbb{Z}_{10^9+7}$ ($\gcd(131, 10^9+7) = 1$) over $A_G$ and the resulting schedule.

### 2. Installation & Live Web Server

```bash
git clone https://github.com/FredyFlow/planificador-horarios-grafos.git
cd planificador-horarios-grafos
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.api.app:app --reload --port 8000
```
Navigate to `http://127.0.0.1:8000` to launch the interactive SVG graph scheduler.

### 3. Running Automated Tests

Execute all 107 automated test cases across the 8 test modules with a single command:

```bash
pytest
```

To run with discrete-core coverage enforcement ($\ge 70\%$ required, **98.2% achieved** on `src/core` — 387/394 statements):

```bash
pytest --cov=src/core --cov-report=term-missing --cov-fail-under=70
```

### 4. Contributors & Roles — Group 3

| # | Team Role | Technical Ownership | Member | Institutional Email |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Leader / Product Owner** | Agile coordination, ESPOCH datasets & benchmarks | **Fredy Jamphier Cárdenas Peñafiel** | `fredy.cardenas@espoch.edu.ec` |
| 2 | **Mathematician / Formal Modeler** | Discrete formalism, clique $\omega(G)$ & Units 4–5 | **Giovanni Isarel Gavilanes Gavilanes** | `giovanni.gavilanes@espoch.edu.ec` |
| 3 | **QA Engineer / Verifier** | Formal verifier & proposition-mapped test suite | **Danixa Juleydi Rodas Riofrío** | `danixa.rodas@espoch.edu.ec` |
| 4 | **Algorithm Developer** | From-scratch Welsh-Powell & DSatur engines | **Joseph Isaías Cuñas Guilcapi** | `darwin.cunias@espoch.edu.ec` |
| 5 | **Documenter / DevOps** | Final LaTeX report, IEEE paper, Git & CI/CD | **William Mauricio Tigasi Toaquiza** | `willia.tigasi@espoch.edu.ec` |
| 6 | **Full Stack / UI Developer** | FastAPI REST service & interactive SVG visualizer | **Geomayra Alexandra Vilca Vilca** | `geomayra.vilca@espoch.edu.ec` |
