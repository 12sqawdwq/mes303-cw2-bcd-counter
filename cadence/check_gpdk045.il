; Run from a scratch project with its own cds.lib. Never open a view for writing.
let((lib cv ok)
  ok = t
  lib = ddGetObj("gpdk045")
  if(lib then
    unless(techGetTechFile(lib)
      printf("CW2 missing gpdk045 technology\n")
      ok = nil
    )
    foreach(cell '("nmos1v" "pmos1v")
      foreach(view '("symbol" "layout")
        cv = dbOpenCellViewByType("gpdk045" cell view "" "r")
        if(cv then
          printf("CW2 opened %s/%s\n" cell view)
          dbClose(cv)
        else
          printf("CW2 missing %s/%s\n" cell view)
          ok = nil
        )
      )
    )
  else
    printf("CW2 missing library gpdk045\n")
    ok = nil
  )
  if(ok then
    printf("CW2 OA PASS\n")
    exit(0)
  else
    printf("CW2 OA FAIL\n")
    exit(1)
  )
)
