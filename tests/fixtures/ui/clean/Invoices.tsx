import logo from "./img/logo.svg";

export function Invoices({ count }: { count: number }) {
  return (
    <section className="panel">
      <img src={logo} alt="Harbor Books" />
      <h2>{count} invoices</h2>
      <button className="focus-visible:outline-2 focus-visible:outline-offset-2" type="button">
        Create invoice
      </button>
    </section>
  );
}
