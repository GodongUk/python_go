import csv
import io

FIELDS = ['fitness', 'sets', 'number', 'weight']

def parse_sales(raw):
    if len(raw) > 100_000:              # 용량이 저거보다 크면 아래 출력
        raise ValueError('파일은 100KB 이하로 준비하세요.')
    try:
        text = raw.decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(text), strict=True) # , .

        if reader.fieldnames != FIELDS:  # 엑셀 필드 맨위 이름 받기
            raise ValueError('필수 열 순서: fitness,sets,number,weight')
        rows = []
        for number, source in enumerate(reader, 2):
            print(source)
            if len(rows) >= 1000:
                raise ValueError('데이터는 1000행 이하로 준비하세요.')
            if set(source) != set(FIELDS) or None in source.values():
                raise ValueError(f'{number}번째 레코드의 열을 확인하세요.')
            fitness = source['fitness'].strip()  #앞에 book book pen 가져오기
            if not fitness or len(fitness) > 40: 
                raise ValueError('운동명은 1~40글자입니다.')
            numeric = []
            for name in ('sets', 'number'):
                value = source[name].strip()
                if not value.isascii() or not value.isdecimal():
                    raise ValueError(f'{name}에는 양의 정수를 입력하세요')
                value = int(value) # 벨류벨류?
                if not 1 <= value <= 1_000_000:
                    raise ValueError(f'{name}은 1~1000000 범위입니다.')
                numeric.append(value)
            weight_text = source['weight'].strip()
            try:
                weight = float(weight_text)
            except ValueError:
                raise ValueError('무게는 숫자로 입력하세요.')

            if not 0 <= weight <= 1000:
                raise ValueError('무게는 0~1000kg 범위입니다.')
            
            rows.append(dict(fitness=fitness, sets=numeric[0], number=numeric[1], weight=weight))
        return rows
    except UnicodeDecodeError as exc:
        raise ValueError('UTF-8 CSV를 사용하세요.') from exc
    except csv.Error as exc:
        raise ValueError('CSV 형식을 확인하세요.') from exc

def summarize(rows):
    by_fitness = {}
    for row in rows:
        name = row['fitness']
        by_fitness[name] = by_fitness.get(name, 0) + row['sets'] * row['number']
    return {'revenue':sum(by_fitness.values()),
            'sets':sum(row['sets'] for row in rows),
            'by_fitness':by_fitness}
