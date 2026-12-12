// Cardápio do 4.27 — preços finais, com IVA.
// Para mudar um preço ou item, edite só este arquivo.
// Cada item: pt / en = nome; dpt / den = descrição curta (opcional);
// price = preço único, ou sizes = [[tamanho, preço], ...] para vários tamanhos.

window.MENU = [
  {
    id: "cafe", pt: "Cafés & chás", en: "Coffee & tea",
    items: [
      { pt: "Café expresso", en: "Espresso", price: 1.00 },
      { pt: "Café duplo", en: "Double espresso", price: 1.60 },
      { pt: "Galão", en: "Galão", den: "Portuguese milky coffee, served in a glass", price: 1.60 },
      { pt: "Cappuccino", en: "Cappuccino", price: 2.20 },
      { pt: "Descafeinado", en: "Decaf", price: 1.20 },
      { pt: "Chá", en: "Tea", price: 1.30 },
      { pt: "Chocolate quente", en: "Hot chocolate", price: 2.50 },
      { pt: "Matcha latte", en: "Matcha latte", dpt: "Quente ou gelado", den: "Hot or iced", price: 3.50 },
      { pt: "Iced coffee", en: "Iced coffee", dpt: "Café gelado com leite", den: "Iced coffee with milk", price: 2.50 },
      { pt: "Ucal", en: "Ucal", den: "Classic Portuguese chocolate milk", price: 2.20 }
    ]
  },
  {
    id: "pastelaria", pt: "Pastelaria", en: "Bakery",
    items: [
      { pt: "Pastel de nata", en: "Pastel de nata", den: "Portuguese custard tart", price: 1.30 },
      { pt: "Bolo de arroz", en: "Bolo de arroz", den: "Portuguese rice-flour muffin", price: 1.60 },
      { pt: "Croissant", en: "Croissant", price: 1.50 },
      { pt: "Pão de Deus", en: "Pão de Deus", den: "Sweet bun with coconut topping", price: 2.00 },
      { pt: "Pão bola", en: "Pão bola", price: 1.00 }
    ]
  },
  {
    id: "comida", pt: "Para comer", en: "Food",
    items: [
      { pt: "Batata frita", en: "Fries", dpt: "150 g", den: "150 g", price: 3.00 },
      { pt: "Tosta mista", en: "Ham & cheese toastie", price: 4.50 },
      { pt: "Tosta de queijo com tomate", en: "Cheese & tomato toastie", price: 4.00 },
      { pt: "Tosta de frango", en: "Chicken toastie", price: 4.50 },
      { pt: "Wrap de atum", en: "Tuna wrap", price: 5.00 },
      { pt: "Wrap de frango", en: "Chicken wrap", price: 5.50 },
      { pt: "Wrap vegan", en: "Vegan wrap", dpt: "Falafel", den: "Falafel", price: 5.50 }
    ]
  },
  {
    id: "cervejas", pt: "Cervejas & sidra", en: "Beer & cider",
    items: [
      { pt: "Imperial", en: "Imperial", dpt: "Cerveja de pressão", den: "Draught beer", sizes: [["20 cl", 1.90], ["30 cl", 2.80], ["50 cl", 4.50]] },
      { pt: "Super Bock", en: "Super Bock", dpt: "33 cl", den: "33 cl", price: 2.80 },
      { pt: "Sagres", en: "Sagres", dpt: "33 cl", den: "33 cl", price: 2.80 },
      { pt: "Heineken", en: "Heineken", dpt: "33 cl", den: "33 cl", price: 3.00 },
      { pt: "Super Bock preta", en: "Super Bock dark", dpt: "33 cl", den: "33 cl", price: 2.80 },
      { pt: "Super Bock sem álcool", en: "Super Bock alcohol-free", dpt: "33 cl", den: "33 cl", price: 2.50 },
      { pt: "Somersby", en: "Somersby", dpt: "Sidra · 33 cl", den: "Cider · 33 cl", price: 3.20 }
    ]
  },
  {
    id: "vinhos", pt: "Vinhos a copo", en: "Wine by the glass",
    items: [
      { pt: "Vinho tinto", en: "Red wine", dpt: "Copo 150 ml", den: "150 ml glass", price: 3.00 },
      { pt: "Vinho branco", en: "White wine", dpt: "Copo 150 ml", den: "150 ml glass", price: 3.00 },
      { pt: "Vinho rosé", en: "Rosé wine", dpt: "Copo 150 ml", den: "150 ml glass", price: 3.00 }
    ]
  },
  {
    id: "cocktails", pt: "Cocktails", en: "Cocktails",
    items: [
      { pt: "Caipirinha", en: "Caipirinha", price: 6.50 },
      { pt: "Mojito", en: "Mojito", price: 8.00 },
      { pt: "Gin tónico", en: "Gin & tonic", price: 8.00 },
      { pt: "Moscow Mule", en: "Moscow Mule", price: 9.00 },
      { pt: "Cuba Libre", en: "Cuba Libre", price: 6.50 },
      { pt: "Aperol Spritz", en: "Aperol Spritz", price: 8.00 },
      { pt: "Sangria", en: "Sangria", dpt: "300 ml", den: "300 ml", price: 6.00 },
      { pt: "Amarguinha", en: "Amarguinha", den: "Bitter almond liqueur from the Algarve", price: 5.00 },
      { pt: "Mamanaus", en: "Mamanaus", price: 6.00 }
    ]
  },
  {
    id: "semalcool", pt: "Sem álcool", en: "Alcohol-free",
    items: [
      { pt: "Mangowangow", en: "Mangowangow", dpt: "Mocktail", den: "Mocktail", price: 4.50 },
      { pt: "Limonada natural", en: "Fresh lemonade", price: 2.50 },
      { pt: "Shake whey", en: "Whey shake", dpt: "Proteína", den: "Protein shake", price: 3.50 },
      { pt: "Shake de soja", en: "Soy shake", dpt: "Vegan", den: "Vegan", price: 3.50 }
    ]
  },
  {
    id: "refrescos", pt: "Refrescos & águas", en: "Soft drinks & water",
    items: [
      { pt: "Água", en: "Still water", dpt: "33 cl", den: "33 cl", price: 1.20 },
      { pt: "Água com gás", en: "Sparkling water", dpt: "25 cl", den: "25 cl", price: 1.50 },
      { pt: "Água tónica", en: "Tonic water", dpt: "20 cl", den: "20 cl", price: 2.00 },
      { pt: "Coca-Cola / Zero", en: "Coca-Cola / Zero", dpt: "33 cl", den: "33 cl", price: 2.00 },
      { pt: "Ice Tea", en: "Ice Tea", dpt: "25 cl", den: "25 cl", price: 2.00 },
      { pt: "Compal", en: "Compal", dpt: "Néctar · 20 cl", den: "Fruit nectar · 20 cl", price: 2.00 },
      { pt: "Sumol", en: "Sumol", dpt: "33 cl", den: "Portuguese fruit soda · 33 cl", price: 2.00 },
      { pt: "Energético", en: "Energy drink", dpt: "25 cl", den: "25 cl", price: 2.50 },
      { pt: "Ginger beer", en: "Ginger beer", dpt: "20 cl", den: "20 cl", price: 3.00 }
    ]
  }
];
