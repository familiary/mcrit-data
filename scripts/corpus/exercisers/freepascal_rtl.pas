{ Free Pascal RTL exerciser for the mcrit-data corpus.

  The corpus fingerprints the Free Pascal run-time library the way it does the
  other compiler families (Golang, Nim, Rust): the RTL is statically linked
  into every FPC program, so a small program that uses the common RTL units
  pulls their functions into one ELF, where SMDA reads them from FPC's own
  symbol table. This exerciser is the driver; the functions recorded are the
  RTL's, not this program's one-line body.

  It touches SysUtils (strings, formatting, conversions, exceptions), Classes
  (TStringList and the streaming core), StrUtils, Math and DateUtils so that a
  representative cross-section of the RTL is linked rather than only the System
  unit that every program carries. Nothing here is operational; it is compiled
  and disassembled, never run as reference data. }
program freepascal_rtl;
{$mode objfpc}{$H+}
uses
  SysUtils, Classes, StrUtils, Math, DateUtils;
var
  s: string;
  l: TStringList;
  i: integer;
  d: double;
begin
  s := UpperCase('free pascal runtime');
  s := Format('%d %s', [42, ReverseString(s)]);
  l := TStringList.Create;
  try
    l.Add(s);
    l.Add(IntToStr(Random(100)));
    l.Add(IntToHex(i, 8));
    l.Sort;
    for i := 0 to l.Count - 1 do
      WriteLn(l[i]);
    d := Sqrt(Power(l.Count, 2)) + Max(1.0, 2.0);
    WriteLn(FloatToStr(d));
    WriteLn(DateTimeToStr(Now));
    WriteLn(StringReplace(s, ' ', '_', [rfReplaceAll]));
  finally
    l.Free;
  end;
end.
