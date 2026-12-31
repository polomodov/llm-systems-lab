export async function readPages(fetchPage) {
  const page = await fetchPage(1);
  return page.rows;
}
