import java.util.*;
import org.apache.jena.rdf.model.*;
import org.apache.jena.riot.RDFDataMgr;
import org.topbraid.shacl.validation.ValidationUtil;
import org.topbraid.shacl.vocabulary.SH;

/** SHACL trên TopBraid SHACL API. Cùng tham số và cùng đầu ra với JenaBench. */
public class TopBraidBench {
  public static void main(String[] a) throws Exception {
    Model shapes = RDFDataMgr.loadModel(a[1]);
    long t0 = System.nanoTime();
    Model m = ModelFactory.createDefaultModel();
    RDFDataMgr.read(m, a[0]);
    long t1 = System.nanoTime();
    Model r = ValidationUtil.validateModel(m, shapes, false).getModel();
    Set<String> bad = new TreeSet<>(); long n = 0;
    for (StmtIterator i = r.listStatements(null, SH.resultMessage, (RDFNode) null); i.hasNext(); n++) bad.add(i.next().getString());
    long t2 = System.nanoTime();
    System.out.printf(Locale.ROOT, "@@{\"load_s\": %.4f, \"validate_s\": %.4f, \"triples\": %d, \"results\": %d, \"bad\": \"%s\"}%n",
        (t1 - t0) / 1e9, (t2 - t1) / 1e9, m.size(), n, String.join(",", bad));
    System.exit(0);
  }
}
