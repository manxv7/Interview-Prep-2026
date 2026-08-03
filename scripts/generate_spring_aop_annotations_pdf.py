#!/usr/bin/env python3
"""Generate Spring AOP + Annotations revision PDF."""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, PageBreak, Spacer

from pdf_common import (
    MARGIN, make_styles, P, code_block, diagram_block, intuition, recite,
    make_table, cover, make_header_footer,
)


def build():
    styles = make_styles()
    out = Path("/workspace/notes/Spring_AOP_and_Annotations_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
        title="Spring AOP and Annotations Revision Notes",
        author="Interview Prep 2026",
    )
    story = []
    cover(
        story, styles,
        "SPRING AOP<br/>&amp; ANNOTATIONS",
        "Interview Study Revision Notes",
        "Stereotypes | AOP | Custom Annotations | @Transactional | @ControllerAdvice",
        "Need, intuition, examples, traps, and recite paragraphs for backend interviews.",
    )
    story.append(PageBreak())

    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "1. @Component Family — What Actually Differs",
        "2. Spring AOP — Need, Intuition, Examples",
        "3. Custom Annotations with AOP",
        "4. Special Interview Annotations",
        "5. @ControllerAdvice — Global Exception Handling",
        "6. @Transactional — Full Deep Dive",
        "7. Bean Scopes &amp; Lifecycle (quick tie-in)",
        "8. Recite Bank",
    ]:
        story.append(P(t, styles["toc"]))
    story.append(PageBreak())

    # ===== 1 COMPONENT FAMILY =====
    story.append(P("1. @Component Family — What Actually Differs", styles["h1"]))
    story.append(P(
        "<b>Core truth:</b> for bean registration, <font face='Courier'>@Service</font>, "
        "<font face='Courier'>@Repository</font>, and <font face='Courier'>@Controller</font> "
        "are meta-annotated with <font face='Courier'>@Component</font> — scanning treats them the same.",
        styles["body"],
    ))
    story.append(diagram_block("""
                    @Component
                   /     |      \\
            @Service  @Repository  @Controller
                                        |
                                  @RestController
                               (= @Controller + @ResponseBody)
""".strip("\n"), styles))
    story.append(intuition(
        "@Component = generic “please manage this.” Others are semantic labels; @Repository adds "
        "real extra behavior.",
        styles,
    ))
    story.append(P("Why specific ones exist", styles["h2"]))
    story.append(P(
        "<b>1) Readability/intent</b> — signals architectural layer.<br/>"
        "<b>2) Extra behavior</b> — mainly <font face='Courier'>@Repository</font>: exception translation "
        "via PersistenceExceptionTranslationPostProcessor → platform exceptions become Spring’s "
        "unchecked <font face='Courier'>DataAccessException</font>.",
        styles["body"],
    ))
    story.append(code_block("""
// Without @Repository: SQLException (checked, tech-specific)
// With @Repository:    DataAccessException (unchecked, portable across JDBC/JPA/Mongo...)
""".strip("\n"), styles))
    story.append(P("@Controller vs @RestController", styles["h2"]))
    story.append(make_table(
        ["", "@Controller", "@RestController"],
        [
            ["Default return", "View name → ViewResolver → HTML", "Response body (JSON/XML)"],
            ["@ResponseBody?", "Needed per method for raw data", "Baked in automatically"],
            ["Typical use", "Server-rendered MVC", "REST APIs"],
        ],
        styles, col_widths=[1.3 * inch, 2.5 * inch, 2.5 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(make_table(
        ["Annotation", "Layer", "Extra beyond @Component?"],
        [
            ["@Component", "Generic", "None"],
            ["@Service", "Business", "None — semantic"],
            ["@Repository", "Data access", "Yes — exception translation"],
            ["@Controller", "Web MVC", "Yes — view-name returns"],
            ["@RestController", "REST API", "Yes — @Controller + @ResponseBody"],
        ],
        styles, col_widths=[1.5 * inch, 1.4 * inch, 3.4 * inch],
    ))

    # ===== 2 AOP =====
    story.append(PageBreak())
    story.append(P("2. Spring AOP — Need, Intuition, Examples", styles["h1"]))
    story.append(P(
        "<b>Need:</b> logging, security, transactions, caching, timing repeat across methods and "
        "pollute business logic. AOP extracts these <b>cross-cutting concerns</b>.",
        styles["body"],
    ))
    story.append(intuition(
        "AOP wraps methods with reusable around-logic without editing those methods. "
        "Gift = business bean; wrapping paper = aspect.",
        styles,
    ))
    story.append(diagram_block("""
Caller → Proxy (advice) → Real Bean method

Aspect = Pointcut (WHERE) + Advice (WHAT)
""".strip("\n"), styles))
    story.append(make_table(
        ["Term", "Meaning"],
        [
            ["Aspect", "Module of cross-cutting logic"],
            ["Join point", "Where advice could run (Spring: mostly method execution)"],
            ["Pointcut", "Expression choosing join points"],
            ["Advice", "Code that runs (before/after/around)"],
            ["Weaving", "Attaching advice — Spring usually runtime proxies"],
        ],
        styles, col_widths=[1.3 * inch, 5.0 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(make_table(
        ["Advice", "When", "Can stop method?", "Change return?"],
        [
            ["@Before", "Before", "Yes (throw)", "No"],
            ["@After", "Always (finally)", "No", "No"],
            ["@AfterReturning", "Success only", "No", "Inspect"],
            ["@AfterThrowing", "Exception only", "No", "No"],
            ["@Around", "Wraps whole call", "Yes (skip proceed)", "Yes — full control"],
        ],
        styles, col_widths=[1.35 * inch, 1.4 * inch, 1.5 * inch, 2.0 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(code_block("""
@Aspect @Component
public class LoggingAspect {
  @Pointcut("execution(* com.example.service.*.*(..))")
  public void serviceLayer() {}

  @Around("serviceLayer()")
  public Object timeIt(ProceedingJoinPoint pjp) throws Throwable {
    long start = System.currentTimeMillis();
    try { return pjp.proceed(); }
    finally { System.out.println(pjp.getSignature() + " " + (System.currentTimeMillis()-start) + "ms"); }
  }
}
// Boot: spring-boot-starter-aop (enables AspectJ auto-proxy)
""".strip("\n"), styles))
    story.append(P(
        "<b>Interview connection:</b> <font face='Courier'>@Transactional</font>, "
        "<font face='Courier'>@Cacheable</font>, <font face='Courier'>@Async</font>, method security "
        "all rely on AOP proxies.",
        styles["body"],
    ))
    story.append(P("Proxy traps", styles["caption"]))
    story.append(code_block("""
// Self-invocation bypasses proxy — advice/@Transactional silently skipped
public void create() { this.placeOrder(); }

// Only Spring-managed beans get advised (not `new OrderService()`)
// Prefer public methods for Spring AOP proxies
// JDK proxy if interface; CGLIB subclass if concrete class (final methods not proxyable)
""".strip("\n"), styles))

    # ===== 3 CUSTOM ANNOTATION AOP =====
    story.append(P("3. Custom Annotations with AOP", styles["h1"]))
    story.append(P(
        "<b>Goal:</b> <font face='Courier'>@LogExecutionTime</font> on a method → pure business body, "
        "no timing boilerplate.",
        styles["body"],
    ))
    story.append(code_block("""
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME) // MUST be RUNTIME for reflection/AOP
public @interface LogExecutionTime {}

@Aspect @Component
public class LoggingAspect {
  @Around("@annotation(LogExecutionTime)")
  public Object logTime(ProceedingJoinPoint jp) throws Throwable {
    long start = System.currentTimeMillis();
    Object result = jp.proceed();
    System.out.println(jp.getSignature() + " executed in " + (System.currentTimeMillis()-start) + "ms");
    return result;
  }
}

@Service
public class OrderService {
  @LogExecutionTime
  public void placeOrder(Order order) { processOrder(order); }
}
""".strip("\n"), styles))
    story.append(intuition(
        "@Around is most powerful — you control whether/when proceed() runs (caching, retry, auth deny).",
        styles,
    ))
    story.append(recite(
        "Define RUNTIME retention annotation, write @Aspect @Component with @Around(\"@annotation(...)\"), "
        "enable AOP. Spring uses JDK/CGLIB proxies; self-invocation skips advice.",
        styles,
    ))

    # ===== 4 SPECIAL ANNOTATIONS =====
    story.append(PageBreak())
    story.append(P("4. Special Interview Annotations", styles["h1"]))
    story.append(make_table(
        ["Annotation", "Need / trap"],
        [
            ["@Autowired", "Inject by type; prefer constructor injection"],
            ["@Qualifier / @Primary", "Disambiguate multiple beans of same type"],
            ["@Value", "Inject property/env values"],
            ["@ConfigurationProperties", "Bind grouped typed config"],
            ["@Configuration + @Bean", "Factory methods for beans (3rd-party/custom)"],
            ["@SpringBootApplication", "@Config + @EnableAutoConfiguration + @ComponentScan"],
            ["@Profile / @ConditionalOn*", "Conditional bean creation"],
            ["@PostConstruct / @PreDestroy", "Init/cleanup callbacks"],
            ["@Lazy", "Delay creation / break cycles (often a smell)"],
            ["@Lookup", "Fresh prototype each call from singleton"],
            ["@PathVariable/@RequestParam/@RequestBody", "HTTP binding"],
            ["@Valid / @Validated", "Trigger bean validation"],
            ["@ExceptionHandler / @ControllerAdvice", "Error handling"],
            ["@Async / @Scheduled / @Cacheable", "AOP-powered features; self-call traps"],
            ["@PreAuthorize / @Secured", "Method security"],
            ["@SpringBootTest / @WebMvcTest / @MockBean", "Testing slices"],
        ],
        styles, col_widths=[2.4 * inch, 3.9 * inch],
    ))
    story.append(Spacer(1, 5))
    story.append(code_block("""
// Multiple candidates
public OrderService(@Qualifier("stripe") PaymentClient client) {}

// Web
@GetMapping("/{id}") Order get(@PathVariable long id) {}
@PostMapping Order create(@Valid @RequestBody OrderRequest req) {}
""".strip("\n"), styles))

    # ===== 5 CONTROLLER ADVICE =====
    story.append(P("5. @ControllerAdvice — Global Exception Handling", styles["h1"]))
    story.append(P(
        "<b>Need:</b> stop duplicating try/catch in every controller — exception handling is "
        "cross-cutting, like AOP concerns.",
        styles["body"],
    ))
    story.append(code_block("""
@RestControllerAdvice  // = @ControllerAdvice + @ResponseBody
public class GlobalExceptionHandler {
  @ExceptionHandler(OrderNotFoundException.class)
  public ResponseEntity<ErrorResponse> handle(OrderNotFoundException ex) {
    return new ResponseEntity<>(new ErrorResponse(ex.getMessage(), 404), HttpStatus.NOT_FOUND);
  }

  @ExceptionHandler(MethodArgumentNotValidException.class)
  public ResponseEntity<Map<String,String>> validation(MethodArgumentNotValidException ex) {
    Map<String,String> errors = new HashMap<>();
    ex.getBindingResult().getFieldErrors()
      .forEach(e -> errors.put(e.getField(), e.getDefaultMessage()));
    return ResponseEntity.badRequest().body(errors);
  }

  @ExceptionHandler(Exception.class)
  public ResponseEntity<ErrorResponse> fallback(Exception ex) {
    return new ResponseEntity<>(new ErrorResponse("Something went wrong", 500),
                                HttpStatus.INTERNAL_SERVER_ERROR);
  }
}
""".strip("\n"), styles))
    story.append(make_table(
        ["Concept", "Detail"],
        [
            ["@ControllerAdvice", "Global; returns often view-oriented"],
            ["@RestControllerAdvice", "JSON body responses for APIs"],
            ["Matching", "Most specific exception type wins"],
            ["Ambiguous", "Same specificity in different advice → startup error"],
            ["Scoping", "basePackages / assignableTypes / annotations"],
            ["Local vs global", "Controller-local @ExceptionHandler overrides advice"],
            ["Mechanism", "DispatcherServlet HandlerExceptionResolver — not classic AOP proxy"],
        ],
        styles, col_widths=[1.7 * inch, 4.6 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(intuition(
        "Throw from controllers/services; advice builds consistent error JSON. Local handler beats global.",
        styles,
    ))

    # ===== 6 TRANSACTIONAL =====
    story.append(PageBreak())
    story.append(P("6. @Transactional — Full Deep Dive", styles["h1"]))
    story.append(P(
        "<b>Need:</b> ACID for multi-step DB work without manual begin/commit/rollback boilerplate.",
        styles["body"],
    ))
    story.append(code_block("""
@Transactional
public void transferMoney(String from, String to, double amount) {
  accountRepo.debit(from, amount);
  accountRepo.credit(to, amount); // if this fails, debit must undo
}
""".strip("\n"), styles))
    story.append(diagram_block("""
Client → Transactional Proxy → begin TX → real method → commit OR rollback
Implemented by TransactionInterceptor (AOP around advice)
""".strip("\n"), styles))
    story.append(P("Rollback rules (#1 trap)", styles["h2"]))
    story.append(code_block("""
// Default: rollback ONLY on unchecked (RuntimeException/Error)
// Checked exceptions do NOT rollback unless:
@Transactional(rollbackFor = Exception.class)
public void placeOrder(...) throws IOException { ... }

@Transactional(noRollbackFor = InsufficientFundsException.class)
""".strip("\n"), styles))
    story.append(P("Propagation", styles["h2"]))
    story.append(make_table(
        ["Propagation", "Behavior"],
        [
            ["REQUIRED (default)", "Join existing or create new; outer rollback rolls back all"],
            ["REQUIRES_NEW", "Suspend outer; independent TX — survives outer rollback (audit logs)"],
            ["NESTED", "Savepoint inside outer TX"],
            ["SUPPORTS", "Join if present; else non-TX"],
            ["MANDATORY", "Must have existing TX or error"],
            ["NEVER / NOT_SUPPORTED", "Must not run in TX / suspend TX"],
        ],
        styles, col_widths=[1.7 * inch, 4.6 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(P("Isolation (quick)", styles["caption"]))
    story.append(P(
        "Dirty read / non-repeatable read / phantom read. Levels: READ_UNCOMMITTED → READ_COMMITTED "
        "(common default) → REPEATABLE_READ → SERIALIZABLE. Stricter = safer, slower.",
        styles["body"],
    ))
    story.append(code_block("""
@Transactional(readOnly = true)  // query optimization / intent
@Service
@Transactional(readOnly = true)
class OrderService {
  @Transactional(readOnly = false) // method overrides class
  public void placeOrder(Order o) { ... }
}
// Self-invocation / non-public / non-Spring bean => TX silently skipped
""".strip("\n"), styles))
    story.append(recite(
        "@Transactional is AOP proxying around ACID boundaries. Default rollback is unchecked-only — "
        "use rollbackFor for critical paths. REQUIRED joins; REQUIRES_NEW is independent (audit). "
        "Self-invocation bypasses the proxy.",
        styles,
    ))

    # ===== 7 BEAN TIE-IN =====
    story.append(P("7. Bean Scopes &amp; Lifecycle (Tie-in)", styles["h1"]))
    story.append(make_table(
        ["Scope", "Meaning"],
        [
            ["singleton (default)", "One shared instance — keep stateless/thread-safe"],
            ["prototype", "New each lookup; no auto @PreDestroy; careful inside singleton"],
            ["request/session", "Web lifetimes"],
        ],
        styles, col_widths=[1.8 * inch, 4.5 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(diagram_block("""
new → DI → @PostConstruct/init → in use → @PreDestroy/destroy
""".strip("\n"), styles))

    # ===== 8 RECITE =====
    story.append(P("8. Recite Bank", styles["h1"]))
    story.append(recite(
        "Stereotypes are @Component underneath; @Repository adds DataAccessException translation; "
        "@RestController = @Controller + @ResponseBody. Spring AOP applies cross-cutting advice via "
        "proxies (JDK/CGLIB); custom annotations need RUNTIME retention and @Around(\"@annotation\"). "
        "@ControllerAdvice centralizes exceptions via MVC resolvers. @Transactional is AOP with "
        "unchecked-default rollback and propagation rules — watch self-invocation.",
        styles,
    ))

    doc.build(
        story,
        onFirstPage=make_header_footer(
            "Spring AOP & Annotations Revision Notes",
            "SDE Interview Prep  |  AOP  |  Annotations  |  Transactions",
        ),
        onLaterPages=make_header_footer(
            "Spring AOP & Annotations Revision Notes",
            "SDE Interview Prep  |  AOP  |  Annotations  |  Transactions",
        ),
    )
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
