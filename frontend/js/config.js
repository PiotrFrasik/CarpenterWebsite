// Where the page gets its data from.
// useMocks: false -> the Django API under apiBaseUrl, on the same address as
//                    the page (nginx on the server, dev_server.py locally),
// useMocks: true  -> JSON files from mocks/ (frontend work without a backend).
export const config = {
  useMocks: false,
  apiBaseUrl: "/api/",
  mocksBaseUrl: "mocks/",
};
