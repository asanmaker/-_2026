// 1. Сумма и разность двух чисел
let sumDiff (a, b) = (a + b, a - b)
let sumDiffCurried a b = (a + b, a - b)

// 2. Сумма целых чисел от a до b включительно
let rec sumRange a b =
    if a > b then 0
    else a + sumRange (a + 1) b

// 3. Хвостовая рекурсия
let sumRangeTail a b =
    let rec loop i acc =
        if i > b then acc
        else loop (i + 1) (acc + i)
    loop a 0

// 4. Светофор. n — число оставшихся переключений
let rec red n =
    printf "красный"
    if n > 0 then
        printf " -> "
        green (n - 1)
and green n =
    printf "зелёный"
    if n > 0 then
        printf " -> "
        yellow (n - 1)
and yellow n =
    printf "жёлтый"
    if n > 0 then
        printf " -> "
        red (n - 1)

// 5. Передача функции сложения в качестве аргумента
let sumTuple (a: int, b: int, c: int, f) = f (a, b, c)
let sumCurried (a: int) (b: int) (c: int) f = f a b c

// 6. Обобщённая функция и вывод типов
let triple a b c = (a, b, c)
let typedTriple a b c = (a + 0, b + 0.0, c + "")

// 7. Сначала передаём операцию, потом задаём её для каждого типа
let combine f a b c = f a b c
let sumInt a b c = combine (fun x y z -> x + y + z) a b c
let sumFloat a b c = combine (fun x y z -> 0.0 + x + y + z) a b c
let sumString a b c = combine (fun x y z -> "" + x + y + z) a b c

// 8. Чётные числа и их степени
let powers =
    [ for x in [1..10] do
          if x % 2 = 0 then
              yield (x, x * x, x * x * x) ]

// 9. Два способа обработать список
let rec squaresIf (xs: int list) =
    if xs.IsEmpty then []
    else xs.Head * xs.Head :: squaresIf xs.Tail

let rec squaresMatch = function
    | [] -> []
    | xs -> xs.Head * xs.Head :: squaresMatch xs.Tail

// 10. Чётные числа и их квадраты. Обычный вызов функций
let isEven x = x % 2 = 0
let square x = x * x

let usual xs =
    let evens = List.sort (List.filter isEven xs)
    let squares = List.map square evens
    let total = List.sum squares
    let folded = List.fold (+) 0 squares
    let pairs = List.zip evens squares
    (total, folded, pairs)

// 11. Оператор потока
let pipeline xs =
    let evens = xs |> List.filter isEven |> List.sort
    let squares = evens |> List.map square
    let total = squares |> List.sum
    let folded = squares |> List.fold (+) 0
    let pairs = squares |> List.zip evens
    (total, folded, pairs)

// 12. Композиция функций
let composition xs =
    let evens = List.filter isEven >> List.sort
    let squares = evens >> List.map square
    let total = squares >> List.sum
    let folded = squares >> List.fold (+) 0
    let pairs = squares >> List.zip (evens xs)
    (total xs, folded xs, pairs xs)

[<EntryPoint>]
let main _ =
    printfn "1. Для 8 и 3: %A и %A" (sumDiff (8, 3)) (sumDiffCurried 8 3)
    printfn "2. Сумма от 1 до 10: %d" (sumRange 1 10)
    printfn "3. Сумма с накопителем: %d" (sumRangeTail 1 10)
    printf "4. Светофор: "
    red 3
    printfn ""

    let s1 = sumTuple (2, 5, 8, fun (x, y, z) -> x + y + z)
    let s2 = sumCurried 2 5 8 (fun x y z -> x + y + z)
    printfn "5. Сумма 2, 5 и 8: %d и %d" s1 s2
    printfn "6. Общий кортеж: %A" (triple true 7 "тест")
    printfn "   Кортеж int, float, string: %A" (typedTriple 3 2.5 "F#")
    printfn "7. int: %d; float: %.1f; string: %s"
        (sumInt 1 2 3) (sumFloat 1.5 2.0 3.0) (sumString "ИУ" "5-" "34Б")
    printfn "8. Число, квадрат, куб: %A" powers

    let numbers = [5; 2; 6; 1; 4; 3]
    printfn "   Исходный список для 9-12: %A" numbers
    printfn "9. Через if: %A" (squaresIf numbers)
    printfn "   Через function: %A" (squaresMatch numbers)
    printfn "   Дальше: (сумма, свёртка, пары)"
    printfn "10. Вызовы функций: %A" (usual numbers)
    printfn "11. Поток |>: %A" (pipeline numbers)
    printfn "12. Композиция >>: %A" (composition numbers)
    0
