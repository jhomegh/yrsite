from website import create_app

yrsite = create_app()

if __name__ == "__main__":
    yrsite.run(debug=True, host='localhost', port=5018)

    
