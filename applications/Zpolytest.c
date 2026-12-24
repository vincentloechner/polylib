/* zpolytest.c
This is a testbench for the Zpolylib (part of polylib manipulating LBLs). */

#include <stdio.h>
#include <polylib/polylib.h>

#define WS 0

char s[128];

int main() {

  Matrix *a=NULL, *b=NULL, *c=NULL, *d=NULL, *e=NULL, *f=NULL;
  Matrix *g; // temp matrix
  LatticeUnion *l1, *l2;
  Polyhedron *A=NULL, *B=NULL, *C=NULL, *D = NULL;
  LBL *ZA=NULL, *ZB=NULL, *ZC=NULL, *ZD=NULL;
  int  nbPol, nbMat, func;

  // The structure of the input file to this program is the following:

  // A line starting with a `#' is considered as a comment.

  // - First a line containing:
  //     M nbMat
  //   Where nbMat is an integer indicating how many Matrices will be given in
  //   the following (max 3). Next the matrices are given in PolyLib format.
  //   For each matrix, the first row is two integers:
  //     nbRows nbColumns
  //   Then the matrix is given row by row.

  // - Then a line containing:
  //     D nbDomain
  //   where nbDomain is an integer indicating how many domains will be given
  //   in the following (max 3). Domains are given in PolyLib format:
  //     the first row is two integers:
  //       nbConstraints dimension
  //     then the constraints line by line in Polylib format.

  // - The last line of the input file contains:
  //     F numTest
  //   which indicates which test will be performed.

  // All lines below are ignored.

  nbPol = nbMat = 0;
  // read matrices
  do {
    fgets(s, 128, stdin);
  }
  while ((*s=='#') ||
	  ((sscanf(s, "D %d", &nbPol)<1) && (sscanf(s, "M %d", &nbMat)<1)));

  switch (nbMat) {

  case 1:
    a = Matrix_Read();
    break;

  case 2:
    a = Matrix_Read();
    b = Matrix_Read();
    break;

  case 3:
    a = Matrix_Read();
    b = Matrix_Read();
    c = Matrix_Read();
    break;
  }

  // read polyhedra
  fgets(s, 128, stdin);
  while ((*s=='#') ||
	 ((sscanf(s, "D %d", &nbPol)<1) && (sscanf(s, "M %d", &nbMat)<1)) )
    fgets(s, 128, stdin);

  switch (nbPol) {

  case 1:
    g = Matrix_Read();
    A = Constraints2Polyhedron(g, WS);
    Matrix_Free(g);
    break;

  case 2:
    g = Matrix_Read();
    A = Constraints2Polyhedron(g, WS);
    Matrix_Free(g);
    g = Matrix_Read();
    B = Constraints2Polyhedron(g, WS);
    Matrix_Free(g);
    break;

  case 3:
    g = Matrix_Read();
    A = Constraints2Polyhedron(g, WS);
    Matrix_Free(g);
    g = Matrix_Read();
    B = Constraints2Polyhedron(g, WS);
    Matrix_Free(g);
    g = Matrix_Read();
    C = Constraints2Polyhedron(g, WS);
    Matrix_Free(g);
    break;
  }

  // read function
  do {
    fgets(s, 128, stdin);
  }
  while((*s=='#') || (sscanf(s, "F %d", &func)<1));

  switch (func) {

  case 1: /* just a test of polylib functions */
    C = DomainUnion(A, B, 200);
    D = DomainConvex(C, 200);
    d = Polyhedron2Constraints(D);
    Matrix_Print(stdout, P_VALUE_FMT, d);
    break;

  case 2: /* AffineHermite */
    if(isNormalLattice(a))
      printf("input matrix is normal\n");
    else
      printf("input matrix is not normal\n");
    AffineHermite(a,&b,&c);
    Matrix_Print(stdout, P_VALUE_FMT, b);
    Matrix_Print(stdout, P_VALUE_FMT, c);
    break;

  case 3: /* LatticeIntersection */
    c = LatticeIntersection(a,b);
    Matrix_Print(stdout, P_VALUE_FMT, c);
    break;

  case 4: /* LatticeIncluded */
    AffineHermite(a, &d, NULL);
    AffineHermite(b, &e, NULL);
    AffineHermite(c, &f, NULL);
    printf(" 2 in 1: %d\n", LatticeIncluded(e, d));
    printf(" 1 in 3: %d\n", LatticeIncluded(f, d));
    printf(" 1 in 2: %d\n", LatticeIncluded(d, e));
    break;

  case 5: /* LatticeDifference */
    l1 = LatticeDifference(a, b);
    l2 = LatticeDifference(b, a);
    printf("L1 - L2:\n");
    PrintLatticeUnion(stdout, P_VALUE_FMT, l1);
    printf("L2 - L1:\n");
    PrintLatticeUnion(stdout, P_VALUE_FMT, l2);
    LatticeUnion_Free(l1);
    LatticeUnion_Free(l2);
    break;

  case 6: /* isEmptyLBL */
    ZA = LBLAlloc(a,A);
    printf("is Empty? :%d\n", isEmptyLBL(ZA));
    break;

  case 7: /* LBLIntersection */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLIntersection(ZA, ZB);
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    break;

  case 8: /* LBLUnion */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLUnion(ZA,ZB);
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    break;

  case 9: /* LBLDifference */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLDifference(ZA, ZB);
    ZD = LBLDifference(ZB, ZA);
    LBLSimplifyEmpty(ZC);
    LBLSimplifyEmpty(ZD);
    printf("A - B = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    printf("\n\nB - A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZD);
    break;

  case 10: /* LBLImage */
    ZA = LBLAlloc(a, A);
    ZC = LBLImage(ZA, b);
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    break;

  case 11: /* LBLPreimage */
    ZA = LBLAlloc(a, A);
    ZC = LBLPreimage(ZA, b);
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    break;

  case 12: /* difference between image of preimage and original*/
    ZA = LBLAlloc(a, A);
    ZC = LBLPreimage(ZA, b);
    ZD = LBLImage(ZC, b);

    printf("PreIm(A) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    printf("Im(PreIm(A)) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    // ZD should be included in ZA
    printf("The image of the preimage is included in the original LBL ");
    printf("(should always be true)? %d\n", LBLIncluded(ZD, ZA));
    ZB = LBLDifference(ZA, ZD);
    printf("The image of the preimage is exactly the original LBL? %d\n",
	    isEmptyLBL(ZB));
    break;

  case 13:  /* LBLSimplifyEmpty */
    ZA = LBLAlloc(a, A);
    printf("A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    LBLSimplifyEmpty(ZA);
    printf("LBLSimplifyEmpty(A) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    break;

  case 14:  /* EmptyLBL */
    ZA = EmptyLBL(3);
    printf("is Empty? :%d\n", isEmptyLBL(ZA));
    break;

  case 15:  /* LBLIncluded */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    printf("A in B  :%d\nB in A  :%d\n",
    LBLIncluded(ZA, ZB),
    LBLIncluded(ZB, ZA));
    break;

  case 16:  /* LBLComplement:
      compute complement of complement and check equality with original */
    ZA = LBLAlloc(a, A);
    ZB = LBLComplement(ZA);
    ZC = LBLComplement(ZB);
    printf("A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    printf("\nComplement(A) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZB);
    printf("\nComplement(Complement(A)) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    printf("\nIs the the complement of the complement the original?\n");
    printf("  A is included in C(C(A)): %d\n", LBLIncluded(ZA, ZC));
    printf("  C(C(A)) is included in A: %d\n", LBLIncluded(ZC, ZA));
    break;

  case 17:  /* LBL2Zdomain and check equality with original */
    ZA = LBLAlloc(a, A);
    printf("A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    ZB = LBL2ZDomain(ZA);
    printf("LBL2ZDomain(A) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZB);

    // check equality between ZA and ZB
    printf("A is included in ZDomain(A): %d\n", LBLIncluded(ZA, ZB));
    printf("ZDomain(A) is included in A: %d\n", LBLIncluded(ZB, ZA));

    // ZC = LBLDifference(ZA, ZB);
    // LBLSimplifyEmpty(ZC);
    // printf("A - ZD(A) = ");
    // LBLPrint(stdout, P_VALUE_FMT, ZC);
    // ZD = LBLDifference(ZB, ZA);
    // LBLSimplifyEmpty(ZD);
    // printf("ZD(A) - A = ");
    // LBLPrint(stdout, P_VALUE_FMT, ZD);
    break;

  case 18:  /* simple LBL2Zdomain + LBLSimplifyEmpty */
    ZA = LBLAlloc(a, A);
    printf("A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    ZB = LBL2ZDomain(ZA);
    LBLSimplifyEmpty(ZB);
    printf("LBLSimplifyEmpty(LBL2ZDomain(A)) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZB);
    break;

  case 19:  /* check that complement(A) inter A = empty */
            /* and complement(A) union A = universe */
    ZA = LBLAlloc(a, A);
    ZB = LBLComplement(ZA);
    printf("A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    printf("\nComplement(A) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZB);

    ZC = LBLIntersection(ZA, ZB);
    LBLSimplifyEmpty(ZC);
    printf("\nA inter Complement(A) (should be empty) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    LBLFree(ZC);

    ZC = UniverseLBL(ZA->Lat->NbRows - 1);
    ZD = LBLUnion(ZA, ZB);
    LBLFree(ZB);
    ZB = LBLDifference(ZC, ZD);
    LBLSimplifyEmpty(ZB);
    printf("\nUniverse - (A union Complement(A)) (should be empty) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZB);
    break;

    case 20:  /* LBLDisjointUnion of the difference between two LBLs */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLDifference(ZB, ZA);
    printf("\nC = B - A = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    ZD = LBLDisjointUnion(ZC);
    printf("\nLBLDisjointUnion(B - A) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZD);
    break;

  case 21:  /* LBLDisjointUnion of the difference between two LBLs */
            /* and check that the result is equal to the original  */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    printf("Computing C = B - A...\n");
    ZC = LBLDifference(ZB, ZA);
    // LBLPrint(stdout, P_VALUE_FMT, ZC);
    ZD = LBLDisjointUnion(ZC);
    printf("Computing D = LBLDisjointUnion(C)...\n");
    // LBLPrint(stdout, P_VALUE_FMT, ZD);
    LBLFree(ZA); ZA = NULL;
    printf("Computing C - D...\n");
    ZA = LBLDifference(ZC, ZD);
    LBLSimplify(ZA);
    printf("Checking that C - D is empty: %d\n", isEmptyLBL(ZA));
    LBLFree(ZA); ZA = NULL;
    printf("Computing D - C...\n");
    ZA = LBLDifference(ZD, ZC);
    LBLSimplify(ZA);
    printf("Checking that D - C is empty: %d\n", isEmptyLBL(ZA));
    break;

  case 22: /* LBLDifference and LBLIntersection, check equality of the union */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLIntersection(ZA, ZB);
    ZD = LBLDifference(ZA, ZB);
    printf("A inter B = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    printf("\n\nA - B = ");
    LBLPrint(stdout, P_VALUE_FMT, ZD);
    LBLFree(ZB);
    ZB = LBLUnion(ZC, ZD);
    printf("\n\ninter union diff = ");
    LBLPrint(stdout, P_VALUE_FMT, ZB);
    // check if ZA == ZB:
    printf("  A is included in (inter union diff): %d\n", LBLIncluded(ZA, ZB));
    printf("  (inter union diff) is included in A: %d\n", LBLIncluded(ZB, ZA));
    break;

  case 23:  /* LBLContainsPoint */
    ZA = LBLAlloc(a, A);
    ZB = LBL2ZDomain(ZA);
    // b should be a matrix of vertices
    for(int i = 0; i < b->NbRows; i++) {
      printf("pt(");
      value_print(stdout, P_VALUE_FMT, b->p[i][0]);
      for(int d = 1 ; d < b->NbColumns; d++) {
        printf(", ");
        value_print(stdout, P_VALUE_FMT, b->p[i][d]);
      }
      printf(") in A: %d;", LBLContainsPoint(ZA, b->p[i]));
      printf(" in ZDomain(A): %d\n", LBLContainsPoint(ZB, b->p[i]));
    }
    break;

  case 24:  /* LBLDisjointUnion of the union of two LBLs */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLUnion(ZA, ZB);
    printf("\nC = A + B = ");
    LBLPrint(stdout, P_VALUE_FMT, ZC);
    ZD = LBLDisjointUnion(ZC);
    printf("\nLBLDisjointUnion(A + B) = ");
    LBLPrint(stdout, P_VALUE_FMT, ZD);
    break;

    case 25: /* LBLIntersection full test: */
    ZA = LBLAlloc(a, A);
    ZB = LBLAlloc(b, B);
    ZC = LBLIntersection(ZA, ZB);
    // commutativity
    ZD = LBLIntersection(ZB, ZA);
    printf("commutativity: %d, %d\n", LBLIncluded(ZC, ZD), LBLIncluded(ZD, ZC));
    // inclusion in original LBLs
    printf("inclusion: %d, %d\n", LBLIncluded(ZC, ZA), LBLIncluded(ZC, ZB));
    // idempotence
    LBLFree(ZD);
    ZD = LBLIntersection(ZC, ZC);
    // ZC == ZD
    printf("idempotence: %d, %d\n", LBLIncluded(ZC, ZD), LBLIncluded(ZD, ZC));

    // // TODO: check that all points of ZC are contained in A and in B.
    // c = Matrix_Alloc(0, 2);
    // C = Constraints2Polyhedron(c, WS);
    // D = Polyhedron_Scan(ZA->P, C, WS);
    break;

  case 100: /* just alloc and normalize */
    ZA = LBLAlloc(a,A);
    LBLPrint(stdout, P_VALUE_FMT, ZA);
    break;

  default:
    printf("? unknown function\n");
  }

  // free 4 allocated matrices, polyhedra, Z-polyhedra.
  if (a)    Matrix_Free(a);
  if (b)    Matrix_Free(b);
  if (c)    Matrix_Free(c);
  if (d)    Matrix_Free(d);
  if (e)    Matrix_Free(e);
  if (f)    Matrix_Free(f);

  if (A)    Domain_Free(A);
  if (B)    Domain_Free(B);
  if (C)    Domain_Free(C);
  if (D)    Domain_Free(D);

  if (ZA)    LBLFree(ZA);
  if (ZB)    LBLFree(ZB);
  if (ZC)    LBLFree(ZC);
  if (ZD)    LBLFree(ZD);

  // free all remaining cache memory of PolyLib:
  polylib_close();

  return 0;
} /* main */
