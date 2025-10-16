import { render, screen } from "@testing-library/react";

import HomePage from "../pages/index";

describe("HomePage", () => {
  it("renders a welcome heading", () => {
    render(<HomePage />);

    expect(
      screen.getByRole("heading", { name: /welcome to zakovat/i })
    ).toBeInTheDocument();
  });
});
