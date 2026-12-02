import { Injectable, NotFoundException } from '@nestjs/common';

import { InjectRepository } from '@nestjs/typeorm';
import { Repository, In } from 'typeorm';

import { FacultyBranch } from './entities/faculty_branch.entity';
import { CreateFacultyBranchDto } from './dto/create-faculty_branch.dto';
import { UpdateFacultyBranchDto } from './dto/update-faculty_branch.dto';

import { User_Accounts } from 'src/user/entities/user.entity';
import { CollegeBranch } from 'src/college_branch/entities/college_branch.entity';

@Injectable()
export class FacultyBranchService {
  constructor(
    @InjectRepository(FacultyBranch)
    private facultyBranchRepo: Repository<FacultyBranch>,

    @InjectRepository(User_Accounts)
    private userRepo: Repository<User_Accounts>,

    @InjectRepository(CollegeBranch)
    private branchRepo: Repository<CollegeBranch>,
  ) {}

  // ==========================================
  // CREATE SINGLE FACULTY BRANCH
  // ==========================================
  async create(dto: CreateFacultyBranchDto) {
    const { user_id, college_branch_id } = dto;

    const user = await this.userRepo.findOne({
      where: { id: user_id },
    });

    if (!user) {
      throw new NotFoundException('User not found');
    }

    const branch = await this.branchRepo.findOne({
      where: { college_branch_id },
    });

    if (!branch) {
      throw new NotFoundException('College branch not found');
    }

    const facultyBranch = this.facultyBranchRepo.create({
      user,
      collegeBranch: branch,
    });

    return this.facultyBranchRepo.save(facultyBranch);
  }

  // ==========================================
  // FIND ALL
  // ==========================================
  async findAll() {
    return this.facultyBranchRepo.find({
      relations: {
        user: {
          department: true,
        },
        collegeBranch: true,
      },
    });
  }

  // ==========================================
  // FIND ONE
  // ==========================================
  async findOne(id: number) {
    const facultyBranch = await this.facultyBranchRepo.findOne({
      where: {
        faculty_branch_id: id,
      },
      relations: {
        user: true,
        collegeBranch: true,
      },
    });

    if (!facultyBranch) {
      throw new NotFoundException(`Faculty branch with ID ${id} not found`);
    }

    return facultyBranch;
  }

  // ==========================================
  // UPDATE SINGLE FACULTY BRANCH
  // ==========================================
  async update(id: number, dto: UpdateFacultyBranchDto) {
    const facultyBranch = await this.findOne(id);

    if (dto.user_id !== undefined) {
      const user = await this.userRepo.findOne({
        where: { id: dto.user_id },
      });

      if (!user) {
        throw new NotFoundException('User not found');
      }

      facultyBranch.user = user;
    }

    if (dto.college_branch_id !== undefined) {
      const branch = await this.branchRepo.findOne({
        where: {
          college_branch_id: dto.college_branch_id,
        },
      });

      if (!branch) {
        throw new NotFoundException('College branch not found');
      }

      facultyBranch.collegeBranch = branch;
    }

    return this.facultyBranchRepo.save(facultyBranch);
  }

  // ==========================================
  // DELETE SINGLE FACULTY BRANCH
  // ==========================================
  async remove(id: number) {
    const facultyBranch = await this.findOne(id);

    await this.facultyBranchRepo.remove(facultyBranch);

    return {
      success: true,
      message: 'Faculty branch deleted successfully',
      faculty_branch_id: id,
    };
  }

  // ==========================================
  // UPDATE MULTIPLE BRANCHES OF A USER
  // ==========================================
  async updateUserBranches(user_id: number, college_branch_ids: number[]) {
    const user = await this.userRepo.findOne({
      where: { id: user_id },
    });

    if (!user) {
      throw new NotFoundException('User not found');
    }

    // Validate branches first before deleting existing records.
    const uniqueBranchIds = [...new Set(college_branch_ids)];

    const branches = await this.branchRepo.find({
      where: {
        college_branch_id: In(uniqueBranchIds),
      },
    });

    if (branches.length !== uniqueBranchIds.length) {
      throw new NotFoundException('One or more college branches not found');
    }

    // Remove previous assignments.
    await this.facultyBranchRepo.delete({
      user: { id: user_id },
    });

    // Create new assignments.
    const newFacultyBranches = branches.map((branch) =>
      this.facultyBranchRepo.create({
        user,
        collegeBranch: branch,
      }),
    );

    if (newFacultyBranches.length === 0) {
      return [];
    }

    return this.facultyBranchRepo.save(newFacultyBranches);
  }
}
