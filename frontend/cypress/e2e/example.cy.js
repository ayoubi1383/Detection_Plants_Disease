// https://on.cypress.io/api

describe('PlantCare AI', () => {
  it('shows the upload landing page', () => {
    cy.visit('/')
    cy.contains('Detect Plant Diseases')
    cy.contains('Upload image')
  })
})
