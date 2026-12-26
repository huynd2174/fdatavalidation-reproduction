import java.util.*;
import org.apache.jena.graph.Graph;
import org.apache.jena.riot.*;
import org.apache.jena.shacl.*;
import org.apache.jena.sparql.graph.GraphFactory;

/** SHACL trên Apache Jena. Tham số: tệp dữ liệu (N-Triples), tệp shape. In: giây nạp, giây kiểm tra, các luật bị vi phạm. */
public class JenaBench {
  public static void main(String[] a) throws Exception {
    Shapes shapes = Shapes.parse(RDFDataMgr.loadGraph(a[1]));
    long t0 = System.nanoTime();
    Graph g = GraphFactory.createDefaultGraph();
    RDFDataMgr.read(g, a[0]);
    long t1 = System.nanoTime();
    ValidationReport r = ShaclValidator.get().validate(shapes, g);
    Set<String> bad = new TreeSet<>();
    r.getEntries().forEach(e -> bad.add(e.message()));
    long t2 = System.nanoTime();
    System.out.printf(Locale.ROOT, "@@{\"load_s\": %.4f, \"validate_s\": %.4f, \"triples\": %d, \"results\": %d, \"bad\": \"%s\"}%n",
        (t1 - t0) / 1e9, (t2 - t1) / 1e9, g.size(), r.getEntries().size(), String.join(",", bad));
    System.exit(0);
  }
}
