import drawing_program
import sys

def main():
    drawing_program.Drawing().start()

if __name__ == '__main__':
    
    if len(sys.argv) > 1:
        first = sys.argv[1]
        if first == '--help':
            help = '''This is final exercise. Its GUI applicatioon for basic paint on canvas
Use mouse, select tools like rectangle and click on canvas below to draw
Change color, line width etc'''
            print(help)
    else:
        main()